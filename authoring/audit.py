from motions import ROOT,HERE,EDITION,ZIP
import base64,json,os,re,sys,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile


def kit():
    with tempfile.TemporaryDirectory() as folder,ZipFile(ROOT/ZIP) as z:
        assert z.testzip() is None
        z.extractall(folder)
        root=Path(folder)
        deck=json.loads((root/'deck.json').read_text(encoding='utf8'))
        assert len(deck)==300
        for c in deck:
            path=root/f'boards/s{c["sheet"]:02}.txt'
            assert path.read_text(encoding='utf8').splitlines()==c['lines']
        for cmd,review in [('check.lua','no'),((HERE/'session_test.lua').as_posix(),'no'),((HERE/'session_test.lua').as_posix(),'yes')]:
            env=dict(os.environ,MOTION_REVIEW=review)
            r=subprocess.run(['nvim','--clean','--noplugin','--headless','-i','NONE','-n','-c','luafile '+cmd,'-c','qa!'],
                cwd=root,capture_output=True,env=env,timeout=90)
            assert not r.returncode,(cmd,r.stderr.decode(errors='replace')[-1500:])
            if cmd!='check.lua' and review=='no':
                assert (root/(EDITION+'-missed.txt')).read_text().strip()=='14.1'
        print(len(deck),'live scratch positions; archive, retry, persisted review and exam passed')

def book():
    import pymupdf as pdf
    d=pdf.open(ROOT/f'{EDITION}.pdf')
    n=len(d);count=0
    assert n==418
    for p in d:
        text=''.join(p.get_text().split())
        assert f'{p.number+1}/{n}' in text and '\ufffd' not in text,p.number+1
        for w in p.get_text('words'):
            assert w[0]>1 and w[2]<353 and w[1]>1 and w[3]<p.rect.height,(p.number+1,w)
        links=p.get_links(); count+=len(links)
        assert links and all(0<=l.get('page',-1)<n for l in links),p.number+1
    for c in json.loads(ZipFile(ROOT/ZIP).read('deck.json')):
        text=''.join(d[6+c['sheet']].get_text().split())
        assert c['id'] in text and c['keys'] in text and c['target'] in text,c['id']
    print(n,'pages;',count,'internal links; verified all printed reference positions')

def site():
    from playwright.sync_api import sync_playwright
    src=ROOT/'index.html';html=src.read_text(encoding='utf8')
    assert src.read_bytes()==(ROOT/(EDITION+'.html')).read_bytes()
    ids=re.findall(' id="([^"]+)"',html)
    assert len(ids)==len(set(ids)) and '<script' not in html
    assert not set(re.findall('href="#([^"]+)"',html))-set(ids)
    assert base64.b64decode(re.search('application/zip;base64,([^"]+)',html)[1])==(ROOT/ZIP).read_bytes()
    with ZipFile(ROOT/ZIP) as z:
        deck={c['id']:c for c in json.loads(z.read('deck.json'))}
        sets=json.loads(z.read('sets.json'));trace=json.loads(z.read('traces.json'));ranges=json.loads(z.read('ranges.json'))
    answers={}
    for id,c in deck.items():
        answers['keys-'+id]=c['keys'];answers['land-'+id]=c['target']
    for i,(_,a,b) in enumerate(sets['contrasts'],1):
        for letter,id in zip('AB',[a,b]):
            answers[f'pairs{i}{letter}']=deck[id]['target'];answers[f'spell{i}{letter}']=deck[id]['keys']
    for i,(a,b) in enumerate(sets['repairs']):
        assert deck[a]['target']!=deck[b]['target']
        answers[f'fix-{1+i//3}-{1+i%3}']=deck[a]['keys']
    for i,g in enumerate(sets['mixed'],1):
        for j,id in enumerate(g,1):answers[f'mix-{i}-{j}']=deck[id]['keys']
    for i,c in enumerate(trace,1):
        for j,pos in enumerate(c['path'],1):answers[f'trace{i}-{j}']=pos
    for i,c in enumerate(ranges,1):answers[f'range-{i}']=c['yank'].replace(' ','<Space>').replace('\n','<NL>')
    keys={id:s.encode('ascii').decode('unicode_escape') for id,s in re.findall(r'<input type="text" id="([^"]+)"[^>]*pattern="([^"]+)"',html)}
    assert keys==answers
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=os.environ.get('BROWSER_CHANNEL','chrome'))
        page=browser.new_page(java_script_enabled=False,offline=True,viewport={'width':360,'height':780})
        page.set_default_timeout(8000)
        page.goto(src.as_uri()); assert page.locator('#home').is_visible()
        page.locator('nav [href="#drills"]').click(); page.locator('#drills [href="#keys"]').click()
        page.locator('#keys [href="#keys14"]').click();page.locator('#keys14 footer a').last.click()
        assert page.url.endswith('#keys15')
        for route in ('keys1','land51','pairs10','spell10','fix1','mix12','trace11','range19'):
            page.goto(src.as_uri()+'#'+route)
            section=page.locator('#'+route)
            assert page.evaluate('document.documentElement.scrollWidth')<=360,route
            field=section.locator('input[type=text]').first
            field.fill('wrong');assert not field.evaluate('e=>e.checkValidity()')
            field.fill(keys[field.get_attribute('id')]);assert field.evaluate('e=>e.checkValidity()')
            section.locator('.reveal label').first.click();body=section.locator('.reveal>div').first
            assert body.is_visible()
            section.locator('.blind input').check(); assert not body.is_visible()
            section.locator('button').click(); assert not field.input_value() and not body.is_visible()
        browser.close()
    print(len(answers),'keys match the archived examples. Offline mobile navigation, reset and blind grading passed.')

if __name__=='__main__':
    for name in sys.argv[1:] or ('book','site','kit'):{'book':book,'site':site,'kit':kit}[name]()
