import re, gen, contextlib, io
from gen import *
with contextlib.redirect_stdout(io.StringIO()): import scenes
def but(k):
    gen.size(k); C=gen.C; N,n=gen.N,gen.n; s=Scene(f'but{k}_',1,0)
    L=[(3,4,3),(2,2,1),(4,2,1),(5,5,3),(6,3,1)][:n]
    T=1.6; mv=[]
    for r,c,d in L: mv.append((T,r,c,d,c if d==3 else N-1-c)); T+=mv[-1][4]*.17+.14+.55
    s.D=T+1.7; s.still=T+.3; end=T+.7
    for c in (2,4): Pawn(s,'b',1,0,c,2)
    Pawn(s,'r',0,N-2,1,1); Pawn(s,'r',1,1,N-2,3); q=C*.846
    for pl in (1,3):
        for r,c in gen.HOMES[pl]:
            x,y=gen.xy(r,c); a,v=s.track(lambda v:f'box-shadow:0 0 0 {v[0]}px rgba(181,67,46,{v[1]})',[(0,(3,0)),(.3,(3,0)),(.31,(3,.8),'ease-out'),(1.4,(24,0))])
            s.under.append(f'<div style="position:absolute;left:{f(x-q/2)}px;top:{f(y-q/2)}px;width:{f(q)}px;height:{f(q)}px;border-radius:50%;{a}{v}"></div>')
    ts=[]; ps=[]
    for t,r,c,d,kk in mv:
        p=Pawn(s,'b',0,r,c,d); ps.append(p); p.state(t-.25,'held'); e=p.go(t,[d]*kk,cell=.17); p.state(e+.05,'in',.14); ts.append(e+.12); s.tr[-1]['end']=e+.3
    for p in ps: p.home(end)
    return s,board_html(s)+pegs_n(s,n,ts,end)
def pegs_n(s,n,ts,reset):
    h='<div style="position:absolute;left:319px;top:944px;display:flex;align-items:center;gap:8px"><span style="font-size:18px;line-height:28px;font-weight:600;color:#1F4E5F;margin-right:6px">Points</span>'
    for t in ts:
        a,v=s.track(lambda v:f'background:{COL["b"] if v else "#CFD6D3"};box-shadow:{"0 2px 3px rgba(29,37,35,.3)" if v else "inset 0 2px 3px rgba(29,37,35,.22)"}',[(0,0),(t,0),(t+.2,1),(reset,1),(reset+.3,0)])
        h+=f'<span style="width:28px;height:28px;border-radius:14px;{a}{v}"></span>'
    return h+'</div>'
out={}
for i in '23456': out[i]=scenes.PARTS[i]
for k in (7,8,9): out[f'1-{k}']=but(k)
frag=''
for k in sorted(out):
    s,h=out[k]; used=set(re.findall(r'animation:([^;"]+)',h)); names={x.strip().split(' ')[0] for u in used for x in re.split(r',(?![^(]*\))',u)}
    css=''.join(c for c in s.css if re.match(r'@keyframes (\S+?)\{',c).group(1) in names)
    h=h.replace(gen.WOOD,'<svg data-bois></svg>').replace('\n','')
    frag+=f'<template id="regle-{k}"><style>{css}</style>{h}</template>\n'
open('fragment.html','w').write(frag); print(len(frag),{k:len(v[1]) for k,v in out.items()})
