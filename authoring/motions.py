"""Motion fixtures. The authored endpoints must agree with unmodified Neovim."""
from pathlib import Path
import json,os,subprocess,tempfile,sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
EDITION='neovim-v1'
ZIP=EDITION+'-examples.zip'

def at(pos):
    return pos if ':' in pos else '1:'+pos

def parse():
    sheets=[]
    for file in sorted(HERE.glob('[0-9]*.txt')):
        chapter,*raw=file.read_text(encoding='utf8').strip().split('\n@@ ')
        assert len(raw)==6,file
        for entry in raw:
            title,buf,*rows=entry.strip().splitlines()
            name,helpkey,rule,*dims=title.split(' :: ')
            lines=buf.removeprefix('> ').replace('·',' ').split('↵')
            width,height=map(int,dims[0].split('x')) if dims else (40,10)
            assert len(lines)<=height and all(s.isascii() for s in lines),name
            n=len(sheets)+1
            cards=[]
            for row in rows:
                if not row:continue
                spec,prompt,note=row.split(' :: ')
                pos,keys,finish=spec.split()
                start,_,mark=pos.partition('@')
                pre,_,keys=keys.rpartition('⇒')
                steps=keys.split('~')
                i=len(cards)+1
                c=dict(id=f'{n:02}.{i}',sheet=n,title=name,chapter=chapter,lines=lines,width=width,height=height,
                       origin=at(start),pre=pre,steps=steps,keys=''.join(steps),target=at(finish),prompt=prompt,note=note)
                if mark:
                    letter,r,col=mark.split(':')
                    c['mark']=[letter,int(r),int(col)]
                assert all(steps) and not c['keys'].isspace() and '___' not in row,row
                cards.append(c)
            assert len(cards)==5,(name,len(cards))
            sheets.append(dict(n=n,name=name,help=helpkey,rule=rule,chapter=chapter,cards=cards))
    return sheets

def measure(cards):
    with tempfile.TemporaryDirectory() as tmp:
        inp=Path(tmp)/'input.json';out=Path(tmp)/'result.json'
        inp.write_text(json.dumps(cards),encoding='utf8')
        args=['nvim','--clean','--headless','--noplugin','-i','NONE','-n','-c','luafile authoring/verify.lua']
        env=dict(os.environ,MOTION_IN=str(inp),MOTION_OUT=str(out))
        proc=subprocess.run(args,cwd=ROOT,env=env,capture_output=True,timeout=100)
        if proc.returncode or not out.exists():raise SystemExit(proc.stderr.decode(errors='replace')[-1400:])
        data=json.loads(out.read_text(encoding='utf8'))
    assert len(data['rows'])==len(cards)
    bad=0
    for c,r in zip(cards,data['rows']):
        c.update(r)
        if (c['target'] and r.get('finish')!=c['target']) or 'error' in r or (c['pre'] and r['start']==c['origin'] and c['pre'][0]!='m'):
            print(c['id'],c['origin'],c['pre'],c['keys'],'expected',c['target'],'got',r)
            bad+=1
    if bad:raise SystemExit(f'{bad} unexpected endpoints')
    return data['profile']

def checked():
    ss=parse()
    cards=[c for s in ss for c in s['cards']]
    profile=measure(cards)
    print(profile,len(cards),'verified motions')
    return ss,profile

def records(name):return (HERE/(name+'.txt')).read_text(encoding='utf8').strip().splitlines()

def extra(ss):
    lookup={c['id']:c for s in ss for c in s['cards']}
    pairs=[]
    for line in records('pairs'):
        refs,title=line.split(' :: ')
        a,b=[lookup[r] for r in refs.split()]
        assert a['start']==b['start'] and a['target']!=b['target'] and a['sheet']==b['sheet'],line
        assert a.get('mark')==b.get('mark') and a['pre']==b['pre'],line
        pairs.append((title,a,b))
    traces=[]
    for i,line in enumerate(records('traces'),1):
        title,spec,positions,note=line.split(' :: ')
        sn,pos,*steps=spec.split()
        expected=[at(p) for p in positions.split()]
        assert len(steps)==len(expected)==4
        c=dict(ss[int(sn)-1]['cards'][0],id=f'T{i:02}',title=title,steps=steps,pre='',origin=at(pos),keys=''.join(steps),target=expected[-1],expected=expected,note=note)
        c.pop('mark',None)
        traces.append(c)
    ranges=[]
    for i,line in enumerate(records('ranges'),1):
        spec,expected,note=line.split(' :: ')
        sn,pos,k=spec.split()
        c=dict(ss[int(sn)-1]['cards'][0],id=f'Y{i:02}',origin=at(pos),steps=[k],keys=k,pre='',note=note,range=True,expected=expected.replace('·',' ').replace('↵','\n'),target=None)
        c.pop('mark',None)
        ranges.append(c)
    measure(traces+ranges)
    for t in traces:assert t['expected']==t['path'],(t['id'],t['path'])
    for c in ranges:
        assert c['yank']==c['expected'],(c['id'],repr(c['yank']))
        assert c['kind']==('V' if c['expected'].endswith('\n') else 'v')
        c['target']=c['finish']
    print(len(pairs),'contrasts,',len(traces)*4,'trace steps,',len(ranges),'operator spans')
    return pairs,traces,ranges

if __name__=='__main__':extra(checked()[0])
