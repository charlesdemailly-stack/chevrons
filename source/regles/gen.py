import re, json, math, pathlib
OUT = pathlib.Path('/home/claude/maquette/project')
C=104; W=C*.73
DR=[-1,0,1,0]; DC=[0,1,0,-1]; N=7; n=3
COL={'b':'#1F4E5F','r':'#B5432E'}; INK={'b':'#1F4E5F','r':'#9A3524'}
ONE='M29 60L50 39L71 60'; TWO='M29 50L50 29L71 50M29 72L50 51L71 72'
GRAIN='M8 24C30 16 66 32 92 22M8 41C30 31 66 49 92 38M8 59C32 51 64 67 92 57M8 77C30 68 66 86 92 76'
def homes_of(N,n): return [[(N-1,2+i) for i in range(n)],[(2+i,0) for i in range(n)],[(0,2+i) for i in range(n)],[(2+i,N-1) for i in range(n)]]
HOMES=homes_of(7,3)
def size(k):
    global N,n,C,W,HOMES
    N=k;n=k-4;C=728/k;W=C*.73;HOMES=homes_of(N,n)
xy=lambda r,c:((c+.5)*C,(r+.5)*C)
def f(v): return ('%.2f'%v).rstrip('0').rstrip('.')
SH={'flat':(1,'inset 0 3px 2px rgba(255,255,255,.2),inset 0 -4px 4px rgba(0,0,0,.18),0 3px 4px rgba(60,40,15,.4),0 0 0 0 rgba(255,250,238,0)'),
 'up':(1.1,'inset 0 3px 2px rgba(255,255,255,.26),inset 0 -4px 4px rgba(0,0,0,.14),0 12px 16px rgba(60,40,15,.45),0 0 0 3px rgba(255,250,238,.85)'),
 'held':(1.2,'inset 0 3px 2px rgba(255,255,255,.26),inset 0 -4px 4px rgba(0,0,0,.14),0 18px 26px rgba(60,40,15,.46),0 0 0 0 rgba(255,250,238,0)'),
 'in':(.91,'inset 0 5px 7px rgba(0,0,0,.42),inset 0 0 0 rgba(0,0,0,0),0 0 0 rgba(60,40,15,0),0 0 0 0 rgba(255,250,238,0)')}
class Scene:
    def __init__(s,name,dur,still): s.name=name; s.D=dur; s.still=still; s.css=[]; s.k=0; s.pawns=[]; s.over=[]; s.under=[]; s.dead=[]
    def track(s,css_of,keys,ease='ease-in-out'):
        """keys: (t, valeur, courbe vers la clé suivante) ; renvoie (animation, style figé)"""
        keys=sorted(keys,key=lambda k:k[0])
        if len(keys)==1 or all(k[1]==keys[0][1] for k in keys): return '',css_of(keys[0][1])
        s.k+=1; nm=f'{s.name}{s.k}'
        if keys[0][0]>0: keys=[(0,keys[0][1])]+keys
        if keys[-1][0]<s.D: keys=keys+[(s.D,keys[-1][1])]
        still=[k for k in keys if k[0]<=s.still][-1][1]
        s.css.append('@keyframes %s{%s}'%(nm,''.join(f"{f4(k[0]/s.D*100)}%{{{css_of(k[1])}{';animation-timing-function:'+k[2] if len(k)>2 and k[2] else ''}}}" for k in keys)))
        return f'animation:{nm} {f(s.D)}s {ease} infinite;',css_of(still)
    def occ(s,t,skip=None):
        o={}
        for p in s.pawns:
            if p is skip: continue
            r=[k for k in p.where if k[0]<=t]; r=r[-1][1:] if r else p.where[0][1:]
            o[r]=p
        for d in s.dead:
            if d.t<=t: o[(d.r,d.c)]=d
        return o
def f4(v): return ('%.3f'%v).rstrip('0').rstrip('.')
class Pawn:
    def __init__(p,s,col,dbl,r,c,d,state='flat',moved=True):
        p.s=s;p.col=col;p.dbl=dbl;p.r=r;p.c=c;p.d=d;p.moved=moved
        p.pos=[(0,xy(r,c))]; p.rot=[(0,d*90)]; p.st=[(0,state)]; p.op=[(0,1)]; p.sh=[(0,(0,0))]; p.where=[(0,r,c)]; p.tw=None; p.a=d*90; p.first=(r,c,d,state); s.pawns.append(p)
    def shake(p,t,d):
        a=(DC[d]*6,DR[d]*6)
        p.sh+=[(t,(0,0)),(t+.07,a),(t+.14,(-a[0]/3,-a[1]/3)),(t+.2,(0,0))]
    def state(p,t,st,dt=.16):
        p.st+=[(t,p.st[-1][1]),(t+dt,st)]
    def go(p,t,dirs,cell=.2,pause=.26,trace=True,check=True,follow=None):
        """dirs : une direction par case. Contrôle chaque pas avec les règles du jeu."""
        s=p.s; occ=s.occ(t,p); r,c,d=p.r,p.c,p.d
        free=lambda r,c,x:((r+DR[x])%N,(c+DC[x])%N) not in occ
        runs=[]
        for x in dirs:
            ok=[]
            if free(r,c,d): ok=[d]
            else:
                L,R,A=(d+3)%4,(d+1)%4,(d+2)%4; l,q=free(r,c,L),free(r,c,R)
                ok=([L] if l else [])+([R] if q else [])+([A] if (not l or not q) and free(r,c,A) else [])
            assert x in ok,(s.name,'coup impossible',r,c,d,x,ok)
            nr,nc=(r+DR[x])%N,(c+DC[x])%N; w=abs(nr-r)>1 or abs(nc-c)>1
            if not runs or runs[-1]['d']!=x or w or runs[-1]['w']: runs.append(dict(d=x,w=w,a=(r,c),k=0,turn=x!=d))
            runs[-1]['k']+=1; runs[-1]['b']=(nr,nc); r,c,d=nr,nc,x
        start=t; pieces=[[xy(p.r,p.c)]]; marks=[[(t,0)]]; E=C/2+32
        def curveof(i):
            wnext=i+1<len(runs) and runs[i+1]['d']==runs[i]['d']; wprev=i>0 and runs[i-1]['d']==runs[i]['d']
            return 'linear' if wnext and wprev else 'ease-in' if wnext else 'ease-out' if wprev else 'ease-in-out'
        for i,q in enumerate(runs):
            x=q['d']
            if q['turn']:
                hit=occ[((q['a'][0]+DR[p.d if i==0 else runs[i-1]['d']])%N,(q['a'][1]+DC[p.d if i==0 else runs[i-1]['d']])%N)]
                pd=p.d if i==0 else runs[i-1]['d']
                hit.shake(t-.02,pd); t+=pause
                da=((x*90-p.a)%360+540)%360-180; p.rot+=[(t-.04,p.a),(t+.1,p.a+da)]; p.a+=da
            a,b=xy(*q['a']),xy(*q['b']); e=curveof(i); T=q['k']*cell+(.14 if e!='linear' else 0); p.pos.append((t,a,e))
            if q['w']:
                out=(a[0]+DC[x]*C,a[1]+DR[x]*C); inn=(b[0]-DC[x]*C,b[1]-DR[x]*C); T=cell*1.5
                p.pos[-1]=(t,a,'linear'); p.pos+=[(t+T,out),(t+T+.001,b)]
                p.op+=[(t,1,'linear'),(t+T,0),(t+T+.001,1)]
                p.tw=p.tw or [[(0,inn)],[(0,0)],[]]
                p.tw[0]+=[(t-.002,p.tw[0][-1][1]),(t-.001,inn,'linear'),(t+T,b)]; p.tw[1]+=[(t,0,'linear'),(t+T,1),(t+T+.001,0)]
                p.tw[2].append((t-.01,x*90))
                pieces[-1].append((a[0]+DC[x]*E,a[1]+DR[x]*E)); marks[-1].append((t+T*.55,len_(pieces[-1])))
                pieces.append([(b[0]-DC[x]*E,b[1]-DR[x]*E),b]); marks.append([(t+T*.45,0),(t+T,len_(pieces[-1]))])
            else:
                p.pos.append((t+T,b)); marks[-1].append((t,len_(pieces[-1]),e)); pieces[-1].append(b); marks[-1].append((t+T,len_(pieces[-1])))
            t+=T
        p.where+=[(t,r,c)]
        if trace: s.tr=getattr(s,'tr',[])+[dict(p=p,pieces=pieces,marks=marks,t0=start,cell=(p.r,p.c),end=None)]
        p.r,p.c,p.d=r,c,d; return t
    def home(p,t):
        """fondu, retour au point de départ de la boucle"""
        r,c,d,st=p.first
        p.op+=[(t,1),(t+.3,0),(t+.5,0),(t+.8,1)]; p.pos+=[(t+.39,p.pos[-1][1]),(t+.4,xy(r,c))]; p.rot+=[(t+.39,p.a),(t+.4,d*90)]; p.st+=[(t+.39,p.st[-1][1]),(t+.4,st)]
    def html(p):
        s=p.s; L=W/2
        a1,v1=s.track(lambda v:f'transform:translate({f(v[0]-L)}px,{f(v[1]-L)}px)',p.pos); a0,v0=s.track(lambda v:f'opacity:{v}',p.op)
        a2,v2=s.track(lambda v:f'scale:{SH[v][0]};box-shadow:{SH[v][1]}',p.st); a3,v3=s.track(lambda v:f'transform:rotate({v}deg)',p.rot); a4,v4=s.track(lambda v:f'transform:translate({f(v[0])}px,{f(v[1])}px)',p.sh)
        both=lambda *a:('animation:'+','.join(x[10:-1] for x in a if x)+';') if any(a) else ''
        z=3 if any(k[1]=='held' for k in p.st) else 1
        def disc(anim,style,rot): return f'<div style="position:absolute;left:0;top:0;width:{f(W)}px;height:{f(W)}px;z-index:{z};{anim}{style}"><div style="width:100%;height:100%;{a4}{v4}"><div style="width:100%;height:100%;border-radius:50%;background:{COL[p.col]};{a2}{v2}"><svg aria-hidden="true" viewBox="0 0 100 100" fill="none" stroke="#F7EFE0" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round" style="display:block;width:100%;height:100%;{rot}"><path d="{TWO if p.dbl else ONE}"></path></svg></div></div></div>'
        h=disc(both(a1,a0),f'{v1};{v0}',f'{a3}{v3}')
        if p.tw:
            t1,w1=s.track(lambda v:f'transform:translate({f(v[0]-L)}px,{f(v[1]-L)}px)',p.tw[0]); t0,w0=s.track(lambda v:f'opacity:{v}',p.tw[1])
            h+=disc(both(t1,t0),f'{w1};opacity:0',f'transform:rotate({p.tw[2][0][1]}deg)')
        return h
def len_(pts): return sum(math.dist(a,b) for a,b in zip(pts,pts[1:]))
def curve(pts):
    o='M%s %s'%tuple(map(f,pts[0]))
    for i in range(1,len(pts)):
        a,b=pts[i-1],pts[i]; c=pts[i+1] if i+1<len(pts) else None
        if not c or abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))<1: o+='L%s %s'%tuple(map(f,b)); continue
        cut=lambda p,q:[p[j]+(q[j]-p[j])*min(16,math.dist(p,q)/2)/math.dist(p,q) for j in(0,1)]
        o+='L%s %sQ%s %s %s %s'%tuple(map(f,[*cut(b,a),*b,*cut(b,c)]))
    return o
class Dead:
    def __init__(d,s,r,c,t=0): d.s=s;d.r=r;d.c=c;d.t=t;d.sh=[(0,(0,0))];d.op=[(0,1)];d.pos=[(0,xy(r,c))];d.st=[(0,(.94,.3))];s.dead.append(d)
    shake=Pawn.shake
    def html(d):
        s=d.s;L=W/2
        a1,v1=s.track(lambda v:f'transform:translate({f(v[0]-L)}px,{f(v[1]-L)}px)',d.pos);a0,v0=s.track(lambda v:f'opacity:{v}',d.op);a4,v4=s.track(lambda v:f'transform:translate({f(v[0])}px,{f(v[1])}px)',d.sh)
        a2,v2=s.track(lambda v:f'scale:{v[0]};box-shadow:inset 0 3px 2px rgba(255,255,255,.2),inset 0 -4px 4px rgba(0,0,0,.18),0 {f(v[1]*40)}px {f(v[1]*50)}px rgba(60,40,15,.45)',d.st)
        an=','.join(x[10:-1] for x in (a1,a0) if x)
        return f'<div style="position:absolute;left:0;top:0;width:{f(W)}px;height:{f(W)}px;z-index:2;{"animation:"+an+";" if an else ""}{v1};{v0}"><div style="width:100%;height:100%;{a4}{v4}"><div style="width:100%;height:100%;border-radius:14%;background:#7B5030;{a2}{v2}"><svg aria-hidden="true" viewBox="0 0 100 100" fill="none" stroke="#5F3B20" stroke-width="3" stroke-linecap="round" style="display:block;width:100%;height:100%"><path d="{GRAIN}"></path></svg></div></div></div>'
class Finger:
    """bout du doigt : coordonnées de l'écran de jeu (1366 × 1024)"""
    def __init__(g,s): g.s=s;g.pos=[];g.op=[(0,0)];g.sc=[(0,1.25)];s.fing=g
    def show(g,t,p): g.pos+=[(t-.01,p)]; g.op+=[(t,0),(t+.25,1)]
    def hide(g,t): g.op+=[(t,1),(t+.25,0)]
    def down(g,t): g.sc+=[(t,1.25),(t+.12,1)]
    def up(g,t): g.sc+=[(t,1),(t+.12,1.25)]
    def to(g,t0,t1,p): g.pos+=[(t0,g.pos[-1][1]),(t1,p)]
    def tap(g,t): g.down(t); g.up(t+.2)
    def follow(g,pawn,t0,t1):
        ks=[k for k in pawn.pos if t0-1e-6<=k[0]<=t1+1e-6]
        g.pos+=[(k[0],board(k[1]),*k[2:]) for k in ks]
    def html(g):
        s=g.s;a1,v1=s.track(lambda v:f'transform:translate({f(v[0]-32)}px,{f(v[1]-32)}px)',g.pos);a0,v0=s.track(lambda v:f'opacity:{v}',g.op);a2,v2=s.track(lambda v:f'scale:{v}',g.sc)
        an=','.join(x[10:-1] for x in (a1,a0) if x)
        return f'<div aria-hidden="true" style="position:absolute;left:0;top:0;width:64px;height:64px;z-index:9;animation:{an};{v1};{v0}"><div style="width:100%;height:100%;border-radius:50%;box-sizing:border-box;border:3px solid #fff;background:rgba(29,37,35,.34);box-shadow:0 6px 14px rgba(29,37,35,.3);{a2}{v2}"></div></div>'
board=lambda q:(319+q[0]+18,148+q[1]+26)
WOOD=re.search(r'<svg aria-hidden="true" width="792".*?</svg>',open('/home/claude/jeu/index.html').read(),re.S).group(0).replace('<path','<path').replace('/>','></path>')
WOOD=WOOD.replace('<svg ','<svg style="position:absolute;left:0;top:0" ',1)
def grid(): return f"background-image:radial-gradient(circle,#C9AD7E 0 6px,transparent 7.5px),linear-gradient(90deg,transparent calc(50% - 2px),#CDB283 calc(50% - 2px) calc(50% + 1px),#F6E9D0 calc(50% + 1px) calc(50% + 2px),transparent calc(50% + 2px)),linear-gradient(180deg,transparent calc(50% - 2px),#CDB283 calc(50% - 2px) calc(50% + 1px),#F6E9D0 calc(50% + 1px) calc(50% + 2px),transparent calc(50% + 2px));background-size:{f(C)}px {f(C)}px;background-position:32px 32px"
def board_html(s,hush=False):
    h=f'<div style="position:absolute;left:287px;top:116px;width:792px;height:792px;border-radius:22px;overflow:hidden;background:#E9D6B4;box-shadow:0 2px 0 #C9AE82,0 22px 44px rgba(29,37,35,.2);isolation:isolate">\n{WOOD}\n<div style="position:absolute;left:0;top:0;width:792px;height:792px;{grid()}"></div>\n<div style="position:absolute;left:32px;top:32px;width:728px;height:728px">'
    q=C*.846
    for pl,hs in enumerate(HOMES):
        k='31,78,95' if pl%2==0 else '181,67,46'
        for r,c in hs:
            x,y=xy(r,c); h+=f'\n<div style="position:absolute;left:{f(x-q/2)}px;top:{f(y-q/2)}px;width:{f(q)}px;height:{f(q)}px;border-radius:50%;background:rgba({k},.16);box-shadow:inset 0 0 0 3px rgba({k},.55)"></div>'
    h+=''.join(s.under)
    tr=''
    for T in getattr(s,'tr',[]):
        col=COL[T['p'].col]; x,y=xy(*T['cell']); a,v=s.track(lambda v:f'opacity:{v}',[(0,0),(T['t0'],0),(T['t0']+.05,.75),(T['end'],.75),(T['end']+.4,0)])
        tr+=f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(C*.355)}" stroke="{col}" stroke-width="3" stroke-dasharray="3 9" style="{a}{v}"></circle>'
        for pts,mk in zip(T['pieces'],T['marks']):
            L=len_(pts); d=curve(pts); keys=[(0,L+30)]+[(m[0],L+30 if m[1]==0 and i==0 else L-m[1],*m[2:]) for i,m in enumerate(mk)]
            if mk[0][1]==0: keys.insert(-len(mk)+1 if len(mk)>1 else len(keys),(mk[0][0]+.001,L)) 
            a1,v1=s.track(lambda v:f'stroke-dashoffset:{f(v)}px',keys); a2,v2=s.track(lambda v:f'opacity:{v}',[(0,.42),(T['end'],.42),(T['end']+.4,0)])
            tr+=f'<path d="{d}" stroke="{col}" stroke-width="6" stroke-dasharray="{f(L)} {f(L+60)}" style="animation:{a1[10:-1]},{a2[10:-1]};{v1};{v2}"></path>'
    if tr: h+=f'\n<svg aria-hidden="true" width="792" height="792" viewBox="-32 -32 792 792" fill="none" stroke-linecap="round" stroke-linejoin="round" style="position:absolute;left:-32px;top:-32px">{tr}</svg>'
    if not hush: h+=''.join('\n'+x.html() for x in s.dead+s.pawns)
    return h+''.join(s.over)+'\n</div>\n</div>'
CHECK='<svg aria-hidden="true" width="34" height="34" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" style="display:block"><path d="M7 18L14 25L27 10"></path></svg>'
def slat(s,i,widths=None,on=None,ok=None,says=(),btn=None):
    """i : 0 bas, 1 gauche, 2 haut, 3 droite. on/ok : [(t,0/1)], says : [(t0,t1,texte)]"""
    x,y,a=[(683,958,0),(237,512,90),(683,66,180),(1129,512,-90)][i]; col='br'[i%2]; k=COL[col]
    widths=widths or [(0,364)]; on=on or [(0,0)]; ok=ok or [(0,0)]
    aw,vw=s.track(lambda v:f'width:{f(v)}px;margin-left:{f(-v/2)}px',widths,'linear')
    fd=[(0,1)]
    for t0,t1,_ in says: fd+=[(t0,1),(t0+.12,0),(t1,0),(t1+.2,1)]
    af,vf=s.track(lambda v:f'opacity:{v}',fd)
    ev=sorted({t for t,_ in on}|{t for t,_ in ok}); at=lambda L,t:[v for q,v in L if q<=t][-1] if [1 for q,v in L if q<=t] else 0
    st=lambda t:2 if at(ok,t) else at(on,t)
    ks=[(0,st(0))]
    for t in ev:
        if t>0 and st(t)!=ks[-1][1]: ks+=[(t,ks[-1][1]),(t+.18,st(t))]
    box=[f'background:#D6DCD9;box-shadow:0 0 0 0 {k},0 0 0 rgba(29,37,35,0)',f'background:#fff;box-shadow:0 0 0 3px {k},0 6px 16px rgba(29,37,35,.14)',f'background:#fff;box-shadow:0 0 0 6px {k},0 12px 28px rgba(29,37,35,.3)']
    ab,vb=s.track(lambda v:box[v],ks)
    h=f'\n<div style="position:absolute;left:{x-364}px;top:{y-26}px;width:728px;height:52px;transform:rotate({a}deg);z-index:1"><div style="position:absolute;left:0;top:0;width:728px;height:52px;border-radius:26px;overflow:hidden;{ab}{vb}"><div style="position:absolute;left:0;top:0;width:728px;height:52px;{af}{vf}"><div style="position:absolute;left:50%;top:0;height:52px;border-radius:26px;background:{k};{aw}{vw}"></div></div>'
    if any(v for _,v in ok):
        ko=[(0,0)]
        for t,v in ok:
            if t>0: ko+=[(t,ko[-1][1]),(t+.16,v)]
        ac,vc=s.track(lambda v:f'opacity:{v};scale:{.3+.7*v}',ko,'cubic-bezier(.3,1.6,.5,1)')
        h+=f'<div style="position:absolute;left:347px;top:9px;{ac}{vc}">{CHECK}</div>'
    for t0,t1,txt in says:
        am,vm=s.track(lambda v:f'opacity:{v}',[(0,0),(t0,0),(t0+.15,1),(t1,1),(t1+.15,0)])
        h+=f'<div style="position:absolute;left:0;top:0;width:728px;height:52px;display:flex;align-items:center;justify-content:center;font-size:24px;line-height:30px;font-weight:600;color:{INK[col]};{am}{vm}">{txt}</div>'
    h+='</div>'
    if btn:
        ab,vb=s.track(lambda v:f'opacity:{v}',[(0,0)]+[q for t,v in btn for q in ((t,1-v),(t+.15,v))])
        h+=f'<div style="position:absolute;left:742px;top:0;width:52px;height:52px;border-radius:26px;background:#fff;box-shadow:0 4px 10px rgba(29,37,35,.16);display:flex;align-items:center;justify-content:center;{ab}{vb}"><svg aria-hidden="true" width="26" height="26" fill="none" stroke="#1D2523" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 5V11H11M5.6 11A8.6 8.6 0 1 1 5 15.6"></path></svg></div>'
    return h+'</div>'
def pegs(s,col,ts,reset,x,y,static=0):
    h=f'\n<div style="position:absolute;left:{x}px;top:{y}px;display:flex;align-items:center;gap:8px"><span style="font-size:18px;line-height:28px;font-weight:600;color:{INK[col]};margin-right:6px">Points</span>'
    for i in range(3):
        t=ts[i] if i<len(ts) else None
        a,v=s.track(lambda v:f'background:{COL[col] if v else "#CFD6D3"};box-shadow:{"0 2px 3px rgba(29,37,35,.3)" if v else "inset 0 2px 3px rgba(29,37,35,.22)"}',[(0,0),(t,0),(t+.2,1),(reset,1),(reset+.3,0)] if t else [(0,0)])
        h+=f'<span style="width:28px;height:28px;border-radius:14px;{a}{v}"></span>'
    return h+'</div>'
def page(fn,title,s,body,extra=''):
    css='\n'.join(s.css) if s else ''
    (OUT/fn).write_text(f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600;700&display=swap">
<style>
body{{margin:0}}
a{{color:inherit;text-decoration:none}}
button{{font:inherit;border:0;padding:0;cursor:pointer}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
</helmet>
<div style="position: relative; width: 1366px; height: 1024px; overflow: hidden; background: #E7EBE9; color: #1D2523; font-family: 'Hanken Grotesk', Helvetica, Arial, sans-serif; font-weight: 600">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1366,"height":1024}}}}'>
class Component extends DCLogic {{ renderVals() {{ return {{}}; }} }}
</script>
</body>
</html>
''')
def rule(i,title,main,detail,s,parts):
    name=lambda k:f'Regle{k}.dc.html'
    pag=''.join(f'<span style="width:32px;height:32px;border-radius:16px;background:#1F4E5F;display:flex;align-items:center;justify-content:center"><svg aria-hidden="true" width="32" height="32" viewBox="0 0 100 100" fill="none" stroke="#F7EFE0" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" style="transform:rotate(90deg)"><path d="{ONE}"></path></svg></span>' if k==i else '<span style="width:14px;height:14px;border-radius:7px;background:#B9C3BF"></span>' for k in range(1,7))
    arrow=lambda d,c:f'<svg aria-hidden="true" width="72" height="72" viewBox="0 0 72 72" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="{d}"></path></svg>'
    bt='width:72px;height:72px;border-radius:36px;display:block;'
    prev=f'<a href="{name(i-1)}" aria-label="Règle précédente" style="{bt}background:#D6DCD9">{arrow("M41 23L28 36L41 49","#1D2523")}</a>' if i>1 else '<span style="width:72px;height:72px"></span>'
    nxt=f'<a href="{name(i+1)}" aria-label="Règle suivante" style="{bt}background:#1F4E5F">{arrow("M31 23L44 36L31 49","#fff")}</a>' if i<6 else f'<a href="MenuRegles.dc.html" aria-label="Fermer les règles" style="{bt}background:#1F4E5F">{arrow("M23 37L32 46L50 26","#fff")}</a>'
    body=f'''<div role="img" aria-label="Démonstration animée" style="position:absolute;left:-186px;top:35px;width:1366px;height:1024px;transform:scale(.9);transform-origin:0 0">
{board_html(s)}{''.join(parts)}
</div>
<a href="MenuRegles.dc.html" aria-label="Fermer les règles" style="position:absolute;left:1254px;top:40px;width:72px;height:72px;border-radius:36px;background:#D6DCD9;display:block"><svg aria-hidden="true" width="72" height="72" fill="none" stroke="#1D2523" stroke-width="4" stroke-linecap="round"><path d="M26 26L46 46M46 26L26 46"></path></svg></a>
<div style="position:absolute;left:920px;top:196px;width:390px;display:flex;flex-direction:column;gap:28px">
<h1 style="margin:0;font-size:68px;line-height:72px;font-weight:700;letter-spacing:-2.2px">{title}</h1>
<p style="margin:0;font-size:31px;line-height:41px;font-weight:600;text-wrap:pretty">{main}</p>
<p style="margin:0;padding-top:26px;border-top:2px solid #1D2523;font-size:24px;line-height:34px;font-weight:500;color:#3F4A46;text-wrap:pretty">{detail}</p>
</div>
<div style="position:absolute;left:920px;top:849px;width:390px;height:72px;display:flex;align-items:center;justify-content:space-between">
{prev}<div style="display:flex;align-items:center;gap:12px">{pag}</div>{nxt}
</div>'''
    page(name(i),title,s,body)
