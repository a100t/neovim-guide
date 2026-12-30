"""One navigation and exercise model drives the scriptless reader and pocket book."""
from html import escape as esc
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from base64 import b64encode
import random,json,re,typst
from motions import HERE,ROOT,EDITION,ZIP,checked,extra

PAGES={}
FIELDS={}
def q(value):return json.dumps(value,ensure_ascii=False)
def chunks(xs,k):return [xs[i:i+k] for i in range(0,len(xs),k)]
def tag(key,label):return f'<a href="#{key}">{esc(label)}</a>'
def num(key):return '§§'+key+'§§'
def coord(x):return tuple(map(int,x.split(':')))
def rows(c,goal=True):
    start=coord(c['start']); dest=coord(c['target']) if goal else None
    for r,text in enumerate(c['lines'],1):
        text=text.replace(' ','·') or '∅'
        for offset in range(0,len(text),c['width']):
            pieces=[]
            for k,ch in enumerate(text[offset:offset+c['width']],offset+1):
                kind=int((r,k)==start)+2*int((r,k)==dest)
                if pieces and pieces[-1][0]==kind:pieces[-1][1]+=ch
                else:pieces.append([kind,ch])
            yield str(r) if not offset else '↳',pieces

def board(c,goal=True):
    web=[];book=[]
    for gutter,pieces in rows(c,goal):
        line=f'<i>{gutter:>2}  </i>'
        for kind,text in pieces:
            css=['','from','to','both'][kind]
            line+=f'<b class="{css}">{esc(text)}</b>' if css else esc(text)
        web.append(line)
        book.append(f'({q(gutter)},('+''.join(f'({k},{q(s)}),' for k,s in pieces)+')),')
    return '<pre>'+ '\n'.join(web)+'</pre>', '#board(('+''.join(book)+'))'

def setup(c):
    parts=[]
    if c.get('mark'):
        m,r,k=c['mark'];parts.append(f'Mark {m} is at {r}:{k}.')
    if c['pre']:parts.append(f'Already run: {c["pre"]} from {c["origin"]}.')
    if c['width']!=40:parts.append(f'Window: {c["width"]} columns × {c["height"]} rows.')
    return ' '.join(parts)

def route(c):return c['start']+' → '+c['target']
def move(keys,where):return f'<div class="move"><kbd>{esc(keys)}</kbd><strong class="point">{esc(where)}</strong></div>'
def solution(c):return move(c['keys'],route(c))+board(c)[0]+'<p>'+esc(c['note'])+'</p>'
def field(id,answer,placeholder,body):
    assert id not in FIELDS and answer
    FIELDS[id]=answer
    pat=''.join('\\u%04x'%ord(ch) for ch in answer)
    return (f'<input type="text" id="{id}" aria-label="{id}: {esc(placeholder)}" required pattern="{pat}" placeholder="{esc(placeholder)}" spellcheck="false" autocomplete="off" autocorrect="off" autocapitalize="off"><span class="feedback"></span>'
            f'<div class="reveal"><input type="checkbox" id="r-{id}"><label for="r-{id}">Answer and rule</label><div>{body}</div></div>')

class Page:
    def __init__(self,key,kicker,title,practice=False):
        assert key not in PAGES,key
        self.key=key;self.n=len(PAGES)+1;PAGES[key]=self
        self.html=[f'<article id="{key}"><header><small>{esc(kicker)}</small><h1>{esc(title)}</h1></header>']
        self.pdf=[f'#mast({q(kicker)}, {q(title)}, {self.n})']
        self.practice=practice
        if practice:self.html.append('<form autocomplete="off"><label class="blind"><input type="checkbox"> Hide feedback until I finish</label>')
    def add(self,h='',p=''):
        if h:self.html.append(h)
        if p:self.pdf.append(p)
    def text(self,t,kind='text'):
        css={'text':'','small':'setup','note':'guide'}[kind]
        self.add(f'<p class="{css}">{esc(t)}</p>',f'#{kind}({q(t)})\n')
    def bar(self,t):self.add(f'<h2>{esc(t)}</h2>',f'#bar({q(t)})')
    def link(self,key,label,dark=False):
        self.add(f'<a class="{"primary" if dark else "topic"}" href="#{key}">{esc(label)} <b>→</b></a>',f'#tag({num(key)},{q(label)},dark:{str(dark).lower()})')
    def tabs(self,links):
        self.add('<div class="tabs">'+''.join(f'<a class="{"on" if k==self.key else ""}" href="#{k}">{esc(v)}</a>' for k,v in links)+'</div>')
    def legend(self):
        self.add('<div class="legend"><span class="from">Start</span><span class="to">Target</span><span class="both">Same</span> · space &nbsp; ∅ empty &nbsp; line:column</div>','#legend()')
    def example(self,c,goal=True):
        if setup(c):self.text(setup(c),'small')
        self.add(*board(c,goal))
    def action(self,k,pos):self.add(move(k,pos),f'#motion({q(k)},{q(pos)})')
    def section(self,title):self.add(f'<section><div class="bar">{esc(title)}</div>',f'#bar({q(title)})')
    def end(self):self.add('</section>')
    def ask(self,id,ans,hint,explain):self.add(field(id,ans,hint,explain),f'#blank({q(hint+"   ____________")})')
    def finish(self,back='home',directory='home',nxt='home'):
        if self.practice:self.add('<div class="actions"><span class="complete">All answers match.</span><button type="reset">Reset this page</button></div></form>')
        self.add('<footer>'+tag(back,'← Back')+tag(directory,'Directory')+tag(nxt,'Next →' if nxt!=directory else 'Finish')+'</footer></article>',f'#foot({self.n})')

def pagekey(prefix,n):return prefix+str(n)
def prevnext(i,size,prefix,home):return (prefix+str(i-1) if i>1 else home,home,prefix+str(i+1) if i<size else home)
def menu(prefix,name,choices,info):
    p=Page(prefix,'Drill directory',name);p.text(info,'note')
    p.add('<div class="grid">')
    for i,t in enumerate(choices,1):p.link(prefix+str(i),f'{i:02}   {t}')
    p.add('</div>');p.link('drills','All drill modes');p.finish('drills','drills',prefix+'1')

GUIDE=[('Start in Normal mode','Use a clean Neovim window. Press Esc if necessary. Keys are case-sensitive. Type gg as two lowercase g keys. G means uppercase G. A number is typed before its motion.'),
       ('One board, two positions','Yellow is the starting character. Mint is the target after the keys. Lavender means the cursor stays put. Reset to the shown start for every example except a Trace.'),
       ('Count from one','The first character of the first line is 1:1. Coordinates use buffer lines and one-based columns. The examples use ASCII and spaces. A dot stands for a space, ∅ for an empty line, and ↳ for a continued display row. Do not type those display symbols.'),
       ('Use the written notation','In the browser type <CR> for Enter, <Space> for the space bar and <BS> for Backspace, including the angle brackets. In Neovim press the actual keys. A character after f, t, F or T is literal. A / or ? pattern needs Enter.'),
       ('Prepared state','Already run means the setup has happened. Start at the yellow character and type only the requested motion. The kit also prepares any named mark. In a fresh scratch buffer ma sets mark a at the cursor.'),
       ('What counts as a motion','A motion specifies another position, often usable as the endpoint for an operator. The motion keys here are built in. The optional Ranges drills use y only as a measuring tool. Jump-list navigation, scrolling commands, text objects and editing commands have different jobs.'),
       ('Defaults matter','The checked Neovim build has startofline off, wrap and wrapscan on, scrolloff zero and whichwrap=b,s. Filetypes can change keyword rules. Older releases may treat jump columns differently. Check :set startofline? and :set iskeyword? when comparing setups.')]
LAUNCH='nvim --clean --noplugin -i NONE -n -c "luafile practice.lua"'
LOCAL=[(':Drill 14','Open the five word-versus-WORD tasks. Start with :Drill 1 for basic steps.'),
       (':Card 14.2','Load one exact exercise by its printed ID. The start and mark or search history are prepared.'),
       (':Check','Compare the actual cursor position with the target. Any route to the right cell passes. Use the HTML drills to check exact keys.'),
       (':Again','Restore the same board. After a miss a retry stays in review until a later first-try success.'),
       (':Reveal','See the suggested keys and record a miss. Type :Advance to move on.'),
       (':Advance','Go to the next exercise. An unchecked card counts as a miss.'),
       (':Shuffle 10','Pick ten tasks without replacement.'),
       (':Exam 10','Submit each position with :Check. Corrections wait until the end. :Advance skips a card.'),
       (':Review','Revisit missed IDs. Only IDs are saved in the extracted folder. No typed commands are recorded.'),
       (':qa!','Exit the dedicated scratch session. Use a fresh session for each launch.')]

def front(ss,profile):
    p=Page('home','Neovim   /   Default motions   /   01','Move from memory.')
    p.text(f'{len(ss)*5} checked routes · {len(ss)} sheets · Normal mode','small')
    p.legend();p.example(ss[13]['cards'][0]);p.action('w','1:1 → 1:5')
    p.text('The dot in user.name is a small word. Press w to reach it. Press W from the same start and the cursor goes all the way to next.')
    for k,label in [('start','How to read a board'),('motions','Motions · choose a topic'),('drills','Drills · choose a mode'),('index','Key index · look up a command'),('local','Live practice in Neovim')]:p.link(k,label,True)
    p.bar('Motions by topic')
    for i,group in enumerate(chunks(ss,6)):
        p.link('ref'+str(group[0]['n']),f'{i*6+1:02}–{i*6+6:02}   '+group[0]['chapter'])
    p.text('Verified in '+profile['version']+' with mappings and plugins out of the motion path.','small');p.finish('home','motions','start')
    p=Page('start','Reading the guide','Start here')
    for k,t in GUIDE:p.bar(k);p.text(t)
    p.legend();p.example(ss[2]['cards'][1]);p.action('^','1:12 → 1:4');p.text('From inside beta, ^ goes to the first letter. The three dots at the left represent indentation.')
    p.link('ref1','Begin with cursor steps',True);p.link('keys1','Start a five-question round');p.finish('home','motions','ref1')
    for mode,title,desc in [('ref','Motion index','Choose one topic. Each sheet contains five worked routes.'),('keys','Write the keys','Start and target are given. Supply the requested spelling, including the count.'),('land','Predict the landing','Read the starting cell and the keys. Enter the destination as line:column, for example 2:7.')]:
        home={'ref':'motions','keys':'keys','land':'land'}[mode]
        p=Page(home,'Directory',title);p.text(desc,'note')
        for i,group in enumerate(chunks(ss,6)):
            p.bar(group[0]['chapter']);p.add('<div class="grid">')
            for s in group:p.link(mode+str(s['n']),f'{s["n"]:02}   {s["name"]}')
            p.add('</div>')
        p.finish('home',home,mode+'1')
    p=Page('index','Reference','Key index');p.text('N stands for a count. X stands for one literal target character. A space between separate commands below means alternatives.','note')
    for group in (HERE/'index.txt').read_text(encoding='utf8').strip().split('\n\n'):
        name,*entries=group.splitlines();p.bar(name)
        for entry in entries:
            key,s,label=entry.split(' :: ');to='ref'+s
            p.add(f'<a class="topic" href="#{to}"><kbd>{esc(key)}</kbd><span>{esc(label)}</span></a>',f'#go({num(to)},grid(columns:(100pt,1fr,24pt),gutter:3pt,align:horizon,num({q(key)}),text(size:12pt,{q(label)}),num({num(to)})))\n')
    p.finish('home','motions','ref1')
    p=Page('drills','Practice','Drill index');p.text('Pick a mode before choosing a topic. Next keeps that mode. Check Hide feedback to try the entire page before grading.','note')
    for k,label in [('keys','Keys · write a motion from a goal'),('land','Landing · predict line:column'),('pairs','Pairs · compare two routes'),('spell','Spell · recover the two motions'),('fix','Repairs · correct a near miss'),('mix','Mixed · five independent targets'),('trace','Trace · follow four successive stops'),('range','Ranges · see the span a motion gives y'),('local','Live · use the real cursor in Neovim')]:p.link(k,label,True)
    p.bar('Three starting points');p.link('keys1','First five · letters and steps');p.link('pairs10','One change · w versus W');p.link('trace5','Keep state · repeat and reverse');p.finish('home','drills','keys1')

def sheets(ss):
    for prefix in ['ref','keys','land']:
        for s in ss:
            n=s['n'];plain=prefix=='ref';predict=prefix=='land';short=str(n)
            p=Page(prefix+short, f'{n:02}  /  '+s['chapter'],s['name'] if plain else ('Landing' if predict else 'Keys')+f' · {n:02}',not plain)
            p.tabs([('ref'+short,'Motions'),('keys'+short,'Keys'),('land'+short,'Landing')])
            if plain:p.text(s['rule'],'note');p.text(':help '+s['help'],'small')
            else:p.text('Predict each final line:column. Each start is independent.' if predict else 'Write just the requested keys. Use <CR>, <Space> or <BS> for named keys.','note')
            p.legend()
            for c in s['cards']:
                p.section(c['id']);p.example(c,not predict)
                if plain:
                    p.action(c['keys'],route(c));p.text(c['note'])
                    if len(c['steps'])>1:p.text('Stops: '+' → '.join(c['path']),'small')
                elif predict:
                    p.action(c['keys'],c['start']+' → ?');p.ask(prefix+'-'+c['id'],c['target'],'line:column',solution(c))
                else:
                    p.action('?',route(c));p.text(c['prompt']);p.ask(prefix+'-'+c['id'],c['keys'],'Motion keys',solution(c))
                p.end()
            if not plain:p.link('ref'+short,'Check the five explanations',True)
            if prefix!='keys':p.link('keys'+short,'Write the keys')
            if not predict:p.link('land'+short,'Predict these landings')
            home='motions' if plain else prefix
            p.link(home,'All topics');p.finish(*prevnext(n,len(ss),prefix,home))

def contrasts(items):
    for mode,label in [('pairs','Predict both landings'),('spell','Recover both spellings')]:
        spelling=mode=='spell'
        menu(mode,label,[x[0] for x in items],'Each side starts at the identical cell in a fresh copy of the board. Compare the two keys only after attempting both.')
        for i,(title,a,b) in enumerate(items,1):
            p=Page(mode+str(i),f'{mode}  /  {i:02}',title,True)
            p.legend();p.example(a,False)
            p.text('Start both routes at '+a['start']+'. '+('Supply the keys for each target.' if spelling else 'Write the final line:column for each command.'),'note')
            for letter,c in zip('AB',(a,b)):
                p.section(letter)
                if spelling:p.action('?',route(c));p.text(c['prompt'])
                else:p.action(c['keys'],c['start']+' → ?')
                p.ask(mode+str(i)+letter,c['keys'] if spelling else c['target'],'Keys' if spelling else 'line:column',solution(c));p.end()
            p.link('contrast'+str(i),'Both solutions and why',True)
            p.link(('pairs' if spelling else 'spell')+str(i),'Predict the landings' if spelling else 'Try the other direction')
            p.finish(*prevnext(i,len(items),mode,mode))
    for i,(title,a,b) in enumerate(items,1):
        p=Page('contrast'+str(i),f'Contrast  /  {i:02}',title);p.legend()
        for letter,c in zip('AB',(a,b)):
            p.section(letter);p.example(c);p.action(c['keys'],route(c));p.text(c['note']);p.end()
        p.link('ref'+str(a['sheet']),'Review the motion sheet');p.link('pairs'+str(i),'Predict both');p.link('spell'+str(i),'Write both');p.finish(*prevnext(i,len(items),'contrast','pairs'))

def challenges(ss,items):
    fixes=[(a,b) if i%2==0 else (b,a) for i,(_,a,b) in enumerate(items)]
    pool=[c for s in ss for c in s['cards'] if c['start']!=c['target']]
    rng=random.Random(5142);rng.shuffle(pool)
    mixed=[]
    for _ in range(24):
        topics=set()
        for _ in range(5):
            idx=next(j for j,c in enumerate(pool) if c['chapter'] not in topics)
            c=pool.pop(idx);topics.add(c['chapter']);mixed.append((c,None))
    for mode,groups in [('fix',chunks(fixes,3)),('mix',chunks(mixed,5))]:
        fixing=mode=='fix';title='Repair a near miss' if fixing else 'Mixed recall'
        desc='Each given motion is valid but misses the mint target. Replace the whole command.' if fixing else 'Five targets from different chapters. Reset to yellow after each one. Supply the exact requested keys.'
        menu(mode,title,[f'Round {i+1:02} · '+', '.join(c['id'] for c,_ in group) for i,group in enumerate(groups)],desc)
        for i,group in enumerate(groups,1):
            p=Page(mode+str(i),f'{title}  /  {i:02}',f'Round {i:02}',True);p.text(desc,'note');p.legend()
            for j,(c,wrong) in enumerate(group,1):
                p.section(f'{j}   /   {c["id"]}');p.example(c)
                if fixing:p.action(wrong['keys'],'Misses → '+wrong['target'])
                p.text(c['prompt']);p.text('Goal: '+route(c),'small')
                p.ask(f'{mode}-{i}-{j}',c['keys'],'Correct keys' if fixing else 'Motion keys',solution(c))
                p.add('',f'#tag({num("ref"+str(c["sheet"]))},"Check {c["id"]}")');p.end()
            p.link(mode,'All rounds');p.finish(*prevnext(i,len(groups),mode,mode))
    return fixes,mixed

def paths(traces,ranges):
    menu('trace','Trace four moves',[c['title'] for c in traces], 'Start once on yellow. Give the position after each successive motion. Keep the preferred column, last search and previous jump as you go.')
    for stage in ['trace','walk']:
        for i,c in enumerate(traces,1):
            test=stage=='trace'
            p=Page(stage+str(i),f'Trace {i:02}  /  '+('Predict' if test else 'Answers'),c['title'],test)
            p.text('Start at '+c['start']+'. Keep moving from each preceding landing. Enter line:column after every step.','note');p.example(c,False)
            prev=c['start']
            for j,(step,answer) in enumerate(zip(c['steps'],c['path']),1):
                cur=dict(c,start=prev,target=answer)
                p.section(f'Step {j}')
                p.action(step,'→ ?' if test else route(cur))
                if test:p.ask(f'{stage}{i}-{j}',answer,'line:column',move(step,route(cur))+board(cur)[0])
                else:p.example(cur)
                p.end();prev=answer
            if test:p.link('walk'+str(i),'Check the complete path',True)
            else:
                p.text(c['note'],'note');p.link('trace'+str(i),'Trace again');p.link('ref'+str(c['sheet']),'Review the motion sheet')
            p.finish(*prevnext(i,len(traces),'trace','trace'))
    menu('range','Ranges with y',[f'{c["keys"]}  ·  {c["title"]}' for c in ranges], 'Optional: inspect the span of a motion. The built-in yank operator y copies that span without changing the buffer. A register is temporary storage for the copied text.')
    for stage in ['range','span']:
        for i,c in enumerate(ranges,1):
            test=stage=='range';p=Page(stage+str(i),f'Range {i:02}  /  '+('Predict' if test else 'Answer'),c['title'],test)
            p.text('Yellow and mint show the motion alone. Now put y before that motion. Which text reaches the register?','note');p.legend();p.example(c);p.action(c['keys'],route(c))
            p.action('y'+c['keys'],'Copy the span')
            visible=c['yank'].replace(' ','·').replace('\n','↵')
            answer=c['yank'].replace(' ','<Space>').replace('\n','<NL>')
            kind='Linewise' if c['kind']=='V' else 'Characterwise'
            if test:
                p.text('Write <Space> for each space and <NL> for every line ending, including a final newline. Copy the case exactly.','small')
                p.ask(f'range-{i}',answer,'Copied text',move(kind,visible)+'<pre class="written">'+esc(answer)+'</pre><p>'+esc(c['note'])+'</p>')
                p.link('span'+str(i),'Check the span',True)
            else:
                p.bar(kind);p.text('· means space. ↵ means newline.','small')
                p.add('<pre class="written">'+esc(visible)+'</pre>',f'#blank({q(visible)})');p.text(c['note']);p.link('range'+str(i),'Try the span again');p.link('ref'+str(c['sheet']),'Review the motion')
            p.finish(*prevnext(i,len(ranges),'range','range'))

def local(profile):
    p=Page('local','Practice kit','Move in Neovim')
    p.text('Extract the ZIP. Open a terminal in its root, at least 52 columns by 24 rows. Run this one command:')
    p.add('<pre class="written">'+esc(LAUNCH)+'</pre>',f'#note({q(LAUNCH)})')
    p.text('Use your normal motion keys to reach the green cell. Then type :Check and Enter. The kit adds session commands only. It does not map any keys.','note')
    for key,body in LOCAL:p.action(key,'');p.text(body)
    p.text('For a target that is already under the cursor, the expected motion makes no progress. The live checker scores only the final position.','small')
    p.text(profile['version'],'small');p.link('drills','Drill index');p.finish('home','drills','home')

def kit(ss,profile,pairs,traces,ranges,fixes,mixed):
    deck=[dict(c,info=setup(c)) for s in ss for c in s['cards']]
    def encode(xs):return json.dumps(xs,ensure_ascii=False,indent=1)+'\n'
    readme=['# Neovim · Default motions · Practice kit','',f'Checked with {profile["version"]}. Start a fresh Neovim process in this directory (at least 52 columns and 24 rows; 80 × 30 recommended):','',f'```sh\n{LAUNCH}\n```','',
        'The cursor is at the start. Reach the green cell using Normal-mode motions, then type `:Check` and press Enter. A dot on a target is a space, ∅ denotes an empty line. The numbers are one-based buffer line and column. No plugins, user mappings or configuration edits are needed.', '',
        *[f'- `{k}` · {desc}' for k,desc in LOCAL], '',
        'The live session checks the cursor position, not keystrokes. It therefore accepts alternative routes. A blocked motion has its target under the initial cursor. Use the offline HTML for exact command spelling, predictions, ranges and multi-step traces.', '',
        'For the checked defaults run `nvim --clean --noplugin --headless -i NONE -n -c "luafile check.lua"` in this folder. The verifier tests the motion deck, trace steps and yank spans in scratch windows. The JSON files carry fixture setup for repeat searches, marks and wrapped windows. The letter X in an abstract command means one literal target character.', '', '## Sheets','']
    with ZipFile(ROOT/ZIP,'w') as z:
        def put(name,body):z.writestr(ZipInfo(name),body.encode('utf8'),compress_type=ZIP_DEFLATED)
        for name in ['practice.lua','engine.lua','check.lua']:
            put(name,(HERE/name).read_text(encoding='utf8').replace('@EDITION@',EDITION))
        put('deck.json',encode(deck));put('traces.json',encode(traces));put('ranges.json',encode(ranges))
        put('sets.json',encode(dict(contrasts=[[name,a['id'],b['id']] for name,a,b in pairs],repairs=[[a['id'],b['id']] for a,b in fixes],mixed=chunks([a['id'] for a,_ in mixed],5))))
        for s in ss:
            n=s['n'];path=f'boards/s{n:02}.txt';answers=f'answers/s{n:02}.md';cards=s['cards']
            readme.append(f'- `:Drill {n}` · [{s["name"]}]({path}) · [Answer key]({answers})')
            put(path,'\n'.join(cards[0]['lines'])+'\n')
            key=['# '+s['name'],'',s['rule'],'',f'`:help {s["help"]}`','']
            for c in cards:key+=['## '+c['id'],'',c['prompt'],setup(c),'',f'```\n{c["keys"]}   {route(c)}\n```',c['note'],'']
            put(answers,'\n'.join(key))
        put('README.md','\n'.join(readme)+'\n')

def emit(ss,profile):
    def page(key):return PAGES[key].n
    head=f'#set document(title:"Neovim · Default motions", date:none)\n#let pages={len(PAGES)}\n#let toc={page("motions")}\n#let practice={page("drills")}\n#let lookup={page("index")}\n'
    body='\n'.join('\n'.join(p.pdf) for p in PAGES.values())
    src=head+(HERE/'layout.typ').read_text(encoding='utf8')+'\n'+re.sub('§§(\\w+)§§',lambda m:str(page(m[1])),body)
    source=ROOT/(EDITION+'.typ');source.write_text(src,encoding='utf8',newline='\n')
    typst.compile(str(source),output=str(ROOT/(EDITION+'.pdf')))
    style=(HERE/'reader.css').read_text(encoding='utf8')
    data=b64encode((ROOT/ZIP).read_bytes()).decode('ascii')
    nav=''.join(tag(k,l) for k,l in [('home','Map'),('motions','Motions'),('drills','Drills'),('index','Keys'),('local','Live')])
    html='\n'.join('\n'.join(p.html) for p in PAGES.values())
    doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Neovim · Default motions</title><style>{style}</style></head><body>
<nav>{nav}<a download="{ZIP}" href="data:application/zip;base64,{data}">ZIP ↓</a></nav>
<main>{html}</main></body></html>\n'''
    for name in ['index',EDITION]:(ROOT/(name+'.html')).write_text(doc,encoding='utf8',newline='\n')
    assert len(set(FIELDS))==len(FIELDS)
    url='https://github.com/a100t/neovim-guide/raw/refs/heads/main/'
    def go(label,key):return f'[{label}]({EDITION}.pdf#page={page(key)})'
    readme=['# Neovim · Default motions', '', f'**[Download the offline trainer]({url}{EDITION}.html)** · [{len(PAGES)}-page pocket PDF]({EDITION}.pdf) · [Live Neovim practice kit]({url}{ZIP}) · [Standalone Typst]({EDITION}.typ)','',
        'Learn the default Normal-mode motions from marked cursor positions. No plugins or remappings. Open `index.html` or the downloaded HTML locally in a modern browser. No network or JavaScript required.', '',
        '```text','user.name next','^   ^     ^','1   5    11','```','',
        'Start on `u`. A lowercase `w` stops on the dot at **1:5**. Uppercase `W` treats `user.name` as one nonblank run and reaches `next` at **1:11**. '+go('See the board','ref14')+' · '+go('Predict both','pairs10')+' · '+go('Write the keys','spell10'),'',
        'Yellow marks the start, mint the target and lavender a motion that stays put. Count lines and columns from **1**. A middle dot shows a space, ∅ an empty line and ↳ a wrapped continuation. Type `<CR>` for Enter, `<Space>` for Space and `<BS>` for Backspace in written drills. Press the actual keys in Neovim.', '',
        '## Motion index','',go('All topics','motions')+' · '+go('Key index','index')+' · '+go('How to read a board','start'),'','| Sheets | Topic |','|---|---|']
    for group in chunks(ss,6):
        a,b=group[0],group[-1];readme.append(f'| {a["n"]:02}–{b["n"]:02} | '+go(a['chapter'],'ref'+str(a['n']))+' |')
    readme+=['','## Drills','', ' · '.join(go(label,k) for k,label in [('drills','Directory'),('keys','Keys'),('land','Landing'),('pairs','Pairs'),('spell','Spell'),('fix','Repairs'),('mix','Mixed'),('trace','Trace'),('range','Ranges'),('local','Live')]),'',
        '- **Keys**: reproduce the requested route. **Landing**: predict a destination as `line:column`. Start each example independently.',
        '- **Pairs** and **Spell**: compare 36 contrasts in both directions. **Repairs**: change a command that reaches the wrong cell. **Mixed**: 24 rounds of five targets.',
        '- **Trace**: predict every stop of 16 four-move sequences. **Ranges**: use the built-in `y` operator to inspect 24 motion spans. It copies without editing. Write `<Space>` and `<NL>` for copied whitespace.',
        '- The HTML checks exact notation. The live trainer checks the actual position, accepting other routes. Use **Hide feedback** to finish a page before grading.', '',
        '## Practise inside Neovim', '', 'Extract the ZIP and run this in its root (80 × 30 terminal recommended):','',f'```sh\n{LAUNCH}\n```','',
        'Move to the green cell, then enter `:Check`. Try `:Advance`, `:Again`, `:Card 14.2`, `:Drill 19`, `:Shuffle 10`, `:Exam 10` or `:Review`. Only missed IDs are saved in the kit. Use `:qa!` to exit this dedicated session.', '',
        f'**{len(ss)} sheets · {len(ss)*5} verified routes · {len(FIELDS)} answer fields.** Checked with `{profile["version"]}`. This build ships with `nostartofline`. Other versions or filetypes may change jump columns, word boundaries or screen geometry. [Build and verification notes](CONTEXT.md) · [Neovim motion help](https://neovim.io/doc/user/motion.html)']
    (ROOT/'README.md').write_text('\n'.join(readme)+'\n',encoding='utf8',newline='\n')
    print(len(PAGES),'pages;',len(FIELDS),'answer fields')

def build():
    PAGES.clear();FIELDS.clear()
    ss,profile=checked();pairs,traces,ranges=extra(ss)
    front(ss,profile);sheets(ss);contrasts(pairs)
    fixes,mixed=challenges(ss,pairs);paths(traces,ranges);local(profile)
    kit(ss,profile,pairs,traces,ranges,fixes,mixed);emit(ss,profile)

if __name__=='__main__':build()
