// Pocket format. No external templates, scripts or images are required.
#let ink = rgb("13283b")
#let dim = rgb("485e70")
#let sea = rgb("006459")
#let paper = rgb("fcfcf7")
#let light = rgb("e3f2ee")
#let sun = rgb("ffdb63")
#let mint = rgb("83efd2")
#let lilac = rgb("f6c7ff")
#let blue = rgb("294e9d")
#let mono = ("Ubuntu Mono", "DejaVu Sans Mono", "Liberation Mono")
#let sans = ("Ubuntu Sans", "Ubuntu", "Segoe UI", "Libertinus Serif")
#set page(width: 354pt, height:auto, margin:17pt, fill:paper)
#set text(font:sans, size:13pt, fill:ink, weight:435, lang:"en")
#set par(leading:5.8pt, spacing:7pt)
#set smartquote(enabled:false)
#show heading: set block(above:0pt,below:0pt)
#show heading: set text(font:sans,size:24pt,weight:800,tracking:-.5pt)
#let cap(s,col:dim) = text(size:9.5pt,tracking:.65pt,weight:750,fill:col,upper(s))
#let num(s,col:sea) = text(font:mono,size:12.4pt,weight:700,fill:col,str(s))
#let go(n, body) = link((page:n,x:0pt,y:0pt),body)
#let mast(k,t,p) = {
  block(width:100%,above:0pt,below:7pt,[#box(fill:sun,radius:2pt,inset:3pt,cap("N",col:ink)) #cap(k,col:sea) #h(1fr)#num(p,col:dim)])
  heading(level:1,t)
  v(6pt)
}
#let foot(p) = {
  v(5pt)
  line(length:100%,stroke:.7pt+rgb("cedadb"))
  set text(size:11pt,weight:680,fill:sea)
  go(1,"Map");h(1fr);go(toc,"Motions");h(1fr);go(practice,"Drills");h(1fr);go(lookup,"Keys");h(1fr);go(calc.max(1,p - 1),"Prev");h(1fr);go(calc.min(pages,p + 1),"Next");h(1fr);num(str(p)+"/"+str(pages),col:dim)
  if p < pages {pagebreak()}
}
#let bar(s)=block(above:12pt,below:5pt,cap(s,col:blue))
#let tag(n,s,dark:false)=go(n,block(width:100%,radius:5pt,inset:(x:8pt,y:6pt),fill:if dark {ink} else {light},above:3pt,below:3pt,{
  let col=if dark {sun} else {sea}
  grid(columns:(1fr,auto),column-gutter:4pt,text(fill:col,size:12.6pt,weight:680,s),num(n,col:col))
}))
#let note(s)=block(fill:light,radius:5pt,width:100%,inset:7pt,above:5pt,below:6pt,text(size:12.3pt,fill:sea,s))
#let small(s)=block(above:4pt,below:4pt,text(size:11.5pt,fill:dim,s))
#let legend()=block(width:100%,above:5pt,below:5pt,{
  set text(size:10.6pt,weight:650)
  box(fill:sun,radius:3pt,inset:3pt,"Start");h(5pt);box(fill:mint,radius:3pt,inset:3pt,"Target");h(5pt);box(fill:lilac,radius:3pt,inset:3pt,"Same");h(1fr);text("· space    ∅ empty    line:col")
})
#let motion(keys,where)=block(above:5pt,below:4pt,grid(columns:(auto,1fr),column-gutter:8pt,align:horizon,
  box(radius:4pt,inset:(x:6pt,y:3pt),fill:ink,text(font:mono,fill:sun,size:15pt,weight:700,ligatures:false,keys)),align(right,text(font:mono,fill:sea,size:13pt,weight:700,where))))
#let board(rows)=block(width:100%,above:5pt,below:5pt,radius:6pt,fill:ink,inset:(x:9pt,y:7pt),{
  set text(font:mono,size:14pt,ligatures:false,kerning:false,fill:white)
  set par(leading:4pt,spacing:0pt)
  for (gutter,pieces) in rows {
    block(above:3.8pt,below:3.8pt,{
      box(width:23pt,text(fill:rgb("a7bccb"),size:12pt,gutter))
      for (kind,s) in pieces {
        if kind==0 {text(s)} else {
          box(fill:(sun,mint,lilac).at(kind - 1),inset:(y:1pt),text(fill:ink,weight:700,s))
        }
      }
    })
  }
})
#let blank(s)=block(width:100%,radius:4pt,above:4pt,below:5pt,inset:6pt,fill:rgb("e7eef5"),text(font:mono,size:12.6pt,fill:dim,ligatures:false,s))
