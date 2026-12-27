from gen import *
import gen
PARTS={}
_rule=rule
def rule(i,t,m,d,s,parts):
    PARTS[str(i)]=(s,board_html(s)+''.join(parts)); css=len(s.css)
    s2=s; _rule(i,t,m,d,s,parts)

# la trace s'efface à `end`
def end(s,t):
    for T in s.tr:
        if T['end'] is None: T['end']=t
# 1 — le but
s=Scene('but',8.6,6.4)
for c in (2,4): Pawn(s,'b',1,0,c,2)
Pawn(s,'r',0,5,1,1); Pawn(s,'r',1,1,5,3)
q=C*.846
for pl in (1,3):
    for r,c in HOMES[pl]:
        x,y=xy(r,c); a,v=s.track(lambda v:f'box-shadow:0 0 0 {v[0]}px rgba(181,67,46,{v[1]})',[(.3,(0,.8),'ease-out'),(1.3,(20,0)),(1.31,(0,0)),(1.5,(0,.8),'ease-out'),(2.5,(20,0))])
        a,v=s.track(lambda v:f'box-shadow:0 0 0 {v[0]}px rgba(181,67,46,{v[1]})',[(0,(3,0)),(.3,(3,0)),(.31,(3,.8),'ease-out'),(1.4,(24,0))])
        s.under.append(f'\n<div style="position:absolute;left:{f(x-q/2)}px;top:{f(y-q/2)}px;width:{f(q)}px;height:{f(q)}px;border-radius:50%;{a}{v}"></div>')
ts=[]; t=1.6; ps=[]
for r,c,d,k in ((3,4,3,4),(2,2,1,4),(4,2,1,4)):
    p=Pawn(s,'b',0,r,c,d); ps.append(p); p.state(t-.25,'held'); e=p.go(t,[d]*k,cell=.17); p.state(e+.05,'in',.14); ts.append(e+.12); end(s,e+.3); t=e+.55
for p in ps: p.home(7.5)
rule(1,'Le but','Pose 3 pions sur les cases de départ adverses.','Un pion arrivé ne bouge plus, mais on peut encore rebondir dessus.',s,[pegs(s,'b',ts,7.5,319,944)])
print('but',ts)
# 2 — avancer
s=Scene('av',8.4,3.4); g=Finger(s)
for c in (2,3,4): Pawn(s,'b',1,0,c,2)
for r in (2,3,4): Pawn(s,'r',0,r,0,1); Pawn(s,'r',1,r,6,3)
p=Pawn(s,'b',0,6,3,0,'up',False); a=Pawn(s,'b',0,6,2,0,'up',False); b=Pawn(s,'b',0,6,4,0,'up',False)
g.show(.6,board(xy(6,3))); g.down(1.0); p.state(1.0,'held'); e=p.go(1.35,[0]*4,cell=.32); g.follow(p,1.35,e); g.up(e+.25); g.to(e+.6,e+1.3,(700,966)); g.tap(e+1.4)
v=e+1.55; p.state(v,'flat'); end(s,v); g.hide(e+1.9)
for o in (a,b): o.state(v,'flat')
p.home(7.3)
for o in (a,b): o.st+=[(7.7,'flat'),(8.0,'up')]
rule(2,'Avancer','Fais glisser ton pion tout droit, aussi loin que tu veux. Puis touche ta réglette pour valider.','À sa première sortie, un pion avance d’au moins 2 cases. Sors d’abord tous tes pions sauf un.',s,[slat(s,0,on=[(0,1),(v,0),(7.9,1)],ok=[(0,0),(e+.25,1),(v,0)]),g.html()])
# 3 — rebondir
s=Scene('reb',8.8,5.6)
Pawn(s,'r',0,3,2,1); Pawn(s,'b',1,4,5,2); Pawn(s,'r',1,1,4,3); Pawn(s,'b',1,5,0,2)
p=Pawn(s,'b',0,6,2,0,'flat',False); t=.9; p.state(t-.25,'held')
# hésitation au premier rebond : deux flèches, une de chaque côté
e=p.go(t,[0]*2+[1]*2+[0]*2+[1]*2,cell=.24,pause=.55)
tb=t+2*.24+.14; x,y=xy(4,2)
for dx,rt in ((-1,-90),(1,90)):
    an,v=s.track(lambda v:f'opacity:{v}',[(0,0),(tb,0),(tb+.12,1),(tb+.62,1),(tb+.85,0)])
    s.over.append(f'\n<svg aria-hidden="true" width="60" height="60" viewBox="0 0 100 100" fill="none" stroke="#1F4E5F" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" style="position:absolute;left:{f(x+dx*76-30)}px;top:{f(y-30)}px;transform:rotate({rt}deg);z-index:4;{an}{v}"><path d="{ONE}"></path></svg>')
p.state(e+.1,'in',.14); end(s,7.0); p.home(7.4); print('reb',e)
rule(3,'Rebondir','Un pion te barre la route ? Tourne à gauche ou à droite, et enchaîne autant de rebonds que tu peux.','On ne saute jamais un pion. Si un côté est bloqué aussi, le demi-tour est permis.',s,[])
# 4 — traverser
s=Scene('tra',8.2,5.6)
for c in (2,3,4): Pawn(s,'b',1,0,c,2)
p=Pawn(s,'b',0,2,1,0); q2=Pawn(s,'r',0,5,4,1); p.state(.6,'held'); e=p.go(.9,[0]*5,cell=.3); p.state(e+.1,'flat')
q2.state(e+.5,'held'); e2=q2.go(e+.8,[1]*5,cell=.3); q2.state(e2+.1,'flat'); end(s,6.6); p.home(7.0); q2.home(7.0); print('tra',e,e2)
rule(4,'Traverser','Sors par un bord : ton pion revient par le bord opposé.','Continue simplement à glisser ton doigt. Seule limite : ne pas finir ton tour sur la case d’où tu es parti.',s,[])
# 5 — le chrono
s=Scene('chr',11.5,6.9)
p=Pawn(s,'b',0,5,3,0); Pawn(s,'b',0,4,1,1); Pawn(s,'b',1,1,2,2); Pawn(s,'r',0,2,1,1); q3=Pawn(s,'r',0,3,5,3); Pawn(s,'r',1,4,5,3)
A=728
p.state(1.9,'held'); e=p.go(2.1,[0]*2,cell=.25); v=e+.3; p.state(v,'flat'); end(s,v)
q3.state(v+1.2,'held'); e=q3.go(v+1.4,[3]*1,cell=.25); w=e+.3; q3.state(w,'flat'); end(s,w)
z=w+3.2
blue=[(0,364),(.3,364),(v,190),(w,330),(z,0),(z+1.9,0),(z+2.2,364)]; red=[(t,A-x) for t,x in blue]
s.D=z+3.6; s.still=z+1; p.home(s.D-1); q3.home(s.D-1); print('chr',v,w,z,s.D)
rule(5,'Le chrono','Le temps que tu prends va à l’équipe adverse. À zéro, elle marque 1 point.','Le tour passe alors au joueur suivant, et les chronos repartent comme au début.',s,
 [slat(s,0,blue,on=[(0,1),(v,0),(w,1),(z+1.9,0),(s.D-.6,1)],says=[(z,z+1.8,'Temps écoulé')]),slat(s,3,red,on=[(0,0),(v,1),(w,0),(z+1.9,1),(s.D-.6,0)]),pegs(s,'r',[z+.5],s.D-1,866,68)])
# 6 — les rounds
s=Scene('rnd',10.2,6.8); g=Finger(s)
def ok(r,c):
    if any((r,c) in h for h in HOMES): return False
    return not any(((a+DR[pl])%N,(b+DC[pl])%N)==(r,c) for pl,h in enumerate(HOMES) for a,b in h)
for c in (2,3,4): Pawn(s,'b',1,0,c,2)
for r in (2,3,4): Pawn(s,'r',0,r,0,1); Pawn(s,'r',1,r,6,3)
D=Dead(s,3,3); a0=1.0; assert ok(3,3) and ok(2,2)
D.pos=[(0,xy(4,2)),(a0+.5,xy(4,2)),(a0+.65,xy(4,3)),(a0+.95,xy(4,3)),(a0+1.1,xy(3,3))]; D.op=[(0,0),(a0,0),(a0+.12,1),(8.9,1),(9.2,0)]; D.st=[(0,(1.08,.4)),(a0+2.6,(1.08,.4)),(a0+2.75,(.94,.1))]
an,vv=s.track(lambda v:f'opacity:{v}',[(0,0),(.2,0),(.45,.6),(a0+2.6,.6),(a0+2.9,0)])
s.under.append(f'\n<div style="position:absolute;left:0;top:0;width:728px;height:728px;{an}{vv}">'+''.join(f'<span style="position:absolute;left:{f(xy(r,c)[0]-13)}px;top:{f(xy(r,c)[1]-13)}px;width:26px;height:26px;border-radius:13px;background:#7B5030"></span>' for r in range(7) for c in range(7) if ok(r,c))+'</div>')
g.show(.55,board(xy(4,2))); g.down(a0-.1); g.pos+=[(a0+.5,board(xy(4,2))),(a0+.65,board(xy(4,3))),(a0+.95,board(xy(4,3))),(a0+1.1,board(xy(3,3)))]; g.up(a0+1.35); g.to(a0+1.5,a0+2.2,(700,966)); g.tap(a0+2.4); g.hide(a0+2.8)
v=a0+2.6
ps=[Pawn(s,'b',0,6,c,0,'flat',False) for c in (2,3,4)]
for o in ps: o.state(v+.2,'up')
m=ps[1]; m.state(v+1.2,'held'); e=m.go(v+1.5,[0]*2+[1]*2,cell=.26,pause=.35)
m.state(e+.5,'flat'); end(s,e+.6)
for o in (ps[0],ps[2]): o.state(e+.5,'flat')
m.home(8.9); print('rnd',e)
rule(6,'Les rounds','L’équipe qui perd un round place un pion mort sur une case marquée, puis commence le suivant.','Le pion mort reste sur le plateau jusqu’à la fin de la partie. Tout le monde peut rebondir dessus.',s,
 [slat(s,0,on=[(0,1),(e+.6,0),(9.4,1)],ok=[(0,0),(a0+1.35,1),(v,0)],says=[(.0,a0-.1,'Place le pion mort')]),g.html()])
# ---------- écrans de jeu : coup refusé ----------
PAUSE='<button aria-label="Pause" style="position:absolute;left:40px;top:40px;width:52px;height:52px;border-radius:26px;background:#D6DCD9;display:flex;align-items:center;justify-content:center;gap:6px"><span style="width:5px;height:18px;border-radius:2px;background:#1D2523"></span><span style="width:5px;height:18px;border-radius:2px;background:#1D2523"></span></button>'
def score(col,p,r):
    k=COL[col]; on=f'background:{k};box-shadow:0 2px 3px rgba(29,37,35,.3)'; off='background:#CFD6D3;box-shadow:inset 0 2px 3px rgba(29,37,35,.22)'
    grp=lambda t,v,w,rad:f'<div style="display:flex;flex-direction:column;justify-content:space-between"><span style="font-size:14px;line-height:16px;color:{INK[col]}">{t}</span><div style="display:flex;gap:7px">'+''.join(f'<span style="width:{w}px;height:28px;border-radius:{rad}px;{on if i<v else off}"></span>' for i in range(3))+'</div></div>'
    pos='left:40px;top:932px' if col=='b' else 'left:1274px;top:241px;transform-origin:0 0;transform:rotate(-90deg)'
    return f'<div style="position:absolute;{pos};height:52px;display:flex;gap:20px">{grp("Points",p,27,14)}{grp("Rounds",r,22,4)}</div>'
def game(fn,title,s,slats,g,sc=((0,0),(0,0))): page(fn,title,s,PAUSE+score('b',*sc[0])+score('r',*sc[1])+board_html(s)+''.join(slats)+g.html())
def start(s,skip=()):
    out={}
    for pl in range(4):
        for i,(r,c) in enumerate(HOMES[pl]):
            if (pl,i) not in skip: out[pl,i]=Pawn(s,'br'[pl%2],pl>1,r,c,pl,'flat',False)
    return out
# A — une seule case
s=Scene('ra',9.4,3.2); g=Finger(s); P=start(s)
for i in range(3): P[0,i].st=[(0,'up')]; P[0,i].first=(*P[0,i].first[:3],'up')
p=P[0,2]; g.show(.5,board(xy(6,4))); g.down(.9); p.state(.9,'held'); e=p.go(1.2,[0],cell=.35); g.follow(p,1.2,e); g.up(e+.2); u=e+.25
b0=u+2.9; g.to(u+.5,b0-.3,board(xy(5,4))); g.down(b0-.15); T=s.tr[0]
# la suite prolonge le même trajet
p.moved=True; e2=p.go(b0,[0]*2,cell=.32); s.tr[0]['end']=8.0; s.tr[1]['end']=8.0; s.tr[1]['cell']=(6,4); s.tr[1]['t0']=0.9
g.follow(p,b0,e2); g.up(e2+.2); g.hide(e2+.7); p.home(8.2); print('ra',u,b0,e2)
game('RefusSortie.dc.html','Coup refusé : une seule case',s,[slat(s,0,on=[(0,1)],ok=[(0,0),(e2+.25,1),(8.2,0)],says=[(u,b0-.15,'Avance d’au moins 2 cases')],btn=[(e+.2,1),(b0-.1,0),(e2+.2,1),(8.2,0)])]+[slat(s,i) for i in (1,2,3)],g)
# B — un pion déjà sorti
s=Scene('rb',6.4,2.0); g=Finger(s); P=start(s,{(0,0),(1,1),(2,2),(3,0)})
o=Pawn(s,'b',0,4,2,0); Pawn(s,'r',0,3,3,1); Pawn(s,'b',1,2,4,2); Pawn(s,'r',1,1,5,0)
for i in (1,2): P[0,i].st=[(0,'up')]
g.show(.5,board(xy(4,2))); g.tap(1.0); g.hide(1.7)
for i in (1,2):
    x,y=xy(6,2+i); an,v=s.track(lambda v:f'box-shadow:0 0 0 {v[0]}px rgba(31,78,95,{v[1]})',[(0,(3,0)),(1.3,(3,0)),(1.31,(3,.95),'ease-out'),(2.5,(32,0))])
    s.under.append(f'\n<div style="position:absolute;left:{f(x-W*.55)}px;top:{f(y-W*.55)}px;width:{f(W*1.1)}px;height:{f(W*1.1)}px;border-radius:50%;z-index:2;{an}{v}"></div>')
game('RefusSortir.dc.html','Coup refusé : pion déjà sorti',s,[slat(s,0,on=[(0,1)],says=[(1.15,4.4,'Sors d’abord un autre pion')])]+[slat(s,i) for i in (1,2,3)],g)
# D — retour à la case de départ
s=Scene('rd',11.6,5.6); g=Finger(s); start(s,{(0,0),(0,1),(1,2),(2,2)})
P4=[o for o in s.pawns if o.col=='b' and not o.dbl][0]; k2=Pawn(s,'b',0,5,3,0); Pawn(s,'r',0,1,1,1); Pawn(s,'b',1,2,4,2); p=Pawn(s,'b',0,4,1,0)
for o in (P4,k2,p): o.st=[(0,'up')]; o.first=(*o.first[:3],'up')
g.show(.4,board(xy(4,1))); g.down(.8); p.state(.8,'held'); e=p.go(1.1,[0]*2+[1]*2+[2]*2+[3]*2,cell=.26,pause=.28); g.follow(p,1.1,e); g.up(e+.2); u=e+.25; b0=u+2.6; g.down(b0-.2)
e2=p.go(b0,[3],cell=.35); s.tr[1]['t0']=.8; s.tr[0]['end']=s.tr[1]['end']=10.2
g.follow(p,b0,e2); g.up(e2+.2); g.hide(e2+.7); p.home(10.4); print('rd',u,b0,e2)
game('RefusRetour.dc.html','Coup refusé : retour au départ',s,[slat(s,0,on=[(0,1)],ok=[(0,0),(e2+.25,1),(10.3,0)],says=[(u,b0-.2,'Termine sur une autre case')],btn=[(e+.2,1),(b0-.15,0),(e2+.2,1),(10.3,0)])]+[slat(s,i) for i in (1,2,3)],g)
# C — pion mort sur une case interdite
s=Scene('rc',8.2,2.4); g=Finger(s); start(s)
D=Dead(s,3,2); t2=5.0; D.op=[(0,0),(t2,0),(t2+.12,1),(7.4,1),(7.7,0)]; D.st=[(0,(1.08,.4))]
assert not ok(5,2) and ok(3,2)
s.under.append('\n<div style="position:absolute;left:0;top:0;width:728px;height:728px;opacity:.55">'+''.join(f'<span style="position:absolute;left:{f(xy(r,c)[0]-13)}px;top:{f(xy(r,c)[1]-13)}px;width:26px;height:26px;border-radius:13px;background:#7B5030"></span>' for r in range(7) for c in range(7) if ok(r,c))+'</div>')
g.show(.8,board(xy(5,2))); g.tap(1.3); g.to(3.9,4.7,board(xy(3,2))); g.tap(t2-.1); g.hide(t2+.8)
game('RefusPionMort.dc.html','Pion mort : case interdite',s,[slat(s,0,on=[(0,1)],ok=[(0,0),(t2+.25,1),(7.5,0)],says=[(1.45,4.6,'Choisis une case marquée')])]+[slat(s,i) for i in (1,2,3)],g,((0,0),(0,1)))
# ---------- menu et pause, avec le bouton ----------
src=open('/home/claude/jeu/index.html').read()
art=re.search(r'<svg role="img" aria-label="Chevrons".*?</svg>\s*</div>',src,re.S).group(0).rsplit('</div>',1)[0]
pill=lambda t,on=0:f'<button aria-pressed="{"true" if on else "false"}" style="height:64px;border-radius:32px;min-width:88px;padding:0 28px;font-size:24px;font-weight:600;background:{"#1D2523" if on else "#D6DCD9"};color:{"#fff" if on else "#1D2523"}">{t}</button>'
def row(t,*ls,first=0,last=0): return f'<div style="display:flex;align-items:center;padding:20px 0;border-top:{"2px solid #1D2523" if first else "1px solid #A9B3AF"};{"border-bottom:1px solid #A9B3AF" if last else ""}"><span style="width:204px;flex:none;font-size:22px;line-height:28px;font-weight:700">{t}</span><div style="display:flex;flex-direction:column;gap:16px">'+''.join(f'<div style="display:flex;gap:12px;align-items:center">{l}</div>' for l in ls)+'</div></div>'
rnd=lambda t,l:f'<button aria-label="{l}" style="width:64px;height:64px;border-radius:32px;background:#fff;font-size:32px;font-weight:600;color:#1D2523;box-shadow:0 3px 8px rgba(29,37,35,.14)">{t}</button>'
play='height:96px;border-radius:48px;font-size:34px;font-weight:700;display:flex;align-items:center;justify-content:center'
menu=f'''<div style="position:absolute;left:0;top:0;width:470px;height:1024px;background:#E9D6B4;overflow:hidden">{art}</div>
<div style="position:absolute;left:470px;top:0;width:896px;height:1024px;box-sizing:border-box;padding:56px 72px 48px;display:flex;flex-direction:column;justify-content:space-between">
<h1 style="margin:0;font-size:76px;line-height:80px;letter-spacing:-2.5px;font-weight:700">Nouvelle partie</h1>
<div>{row('Joueurs',pill(2)+pill(3)+pill(4,1),first=1)}{row('Plateau',pill('7 × 7',1)+pill('8 × 8')+pill('9 × 9'))}{row('Chrono',pill('Sans')+pill('Même temps',1)+pill('Par équipe'),rnd('−','Moins de temps')+'<span style="width:110px;height:64px;border-radius:14px;background:#1D2523;color:#fff;display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:700">1:00</span>'+rnd('+','Plus de temps'))}{row('Rounds à gagner',pill(1)+pill(2)+pill(3,1))}{row('Trace du trajet',pill('Oui',1)+pill('Non'),last=1)}</div>
<div style="display:flex;justify-content:space-between"><a href="Regle1.dc.html" style="width:270px;{play};font-size:28px;font-weight:600;background:#D6DCD9;color:#1D2523">Règles du jeu</a><button style="width:320px;{play};background:#1F4E5F;color:#fff;box-shadow:0 3px 0 #143743,0 14px 26px rgba(31,78,95,.28)">Jouer</button></div>
</div>'''
page('MenuRegles.dc.html','Menu avec le bouton Règles',None,menu)
s=Scene('pa',1,0)
b='height:72px;border-radius:36px;background:#DDE3E0;color:#1D2523;font-size:24px;font-weight:600;display:flex;align-items:center;justify-content:center'
card=f'''<div style="position:absolute;left:453px;top:230px;width:460px;box-sizing:border-box;padding:44px 48px 48px;border-radius:28px;background:#F6F8F7;box-shadow:0 24px 48px rgba(60,40,15,.3);display:flex;flex-direction:column;gap:14px;z-index:10"><h1 style="margin:0 0 14px;font-size:60px;line-height:64px;letter-spacing:-2px;font-weight:700">Pause</h1><button style="height:84px;border-radius:42px;background:#1F4E5F;color:#fff;font-size:28px;font-weight:700">Reprendre</button><button style="{b}">Recommencer à zéro</button><button style="{b}">Changer les réglages</button><span style="height:1px;margin:12px 0;background:#A9B3AF"></span><a href="Regle1.dc.html" style="{b}">Règles du jeu</a></div>'''
page('PauseRegles.dc.html','Pause avec le bouton Règles',s,score('b',1,0)+score('r',0,1)+board_html(s,True)+slat(s,0,[(0,300)])+slat(s,1,[(0,428)])+slat(s,2,[(0,300)])+slat(s,3,[(0,428)])+card)
