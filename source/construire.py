"""Construit l'application à partir de source/jeu.html :  python3 source/construire.py [numéro d'icône]"""
import hashlib,json,re,subprocess,sys,pathlib
ici=pathlib.Path(__file__).resolve().parent; app=ici.parent; sys.path.insert(0,str(ici))
from icones import ICONES
choix=sys.argv[1] if len(sys.argv)>1 else '1'
h=(ici/'jeu.html').read_text()
def un(a,b,n=1):
    global h; assert h.count(a)==n,(h.count(a),a[:70]); h=h.replace(a,b)
h,k=re.subn(r'<meta name="claude:search".*?>\n','',h); assert k==1
h,k=re.subn(r'<link rel="stylesheet" href="https://fonts[^>]*>\n','''<meta name="robots" content="noindex">
<meta name="description" content="Jeu de plateau pour 2 à 4 joueurs sur une tablette.">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icones/180.png">
<link rel="icon" href="icones/192.png">
''',h); assert k==1
un('initial-scale=1, maximum-scale=1','initial-scale=1, viewport-fit=cover, maximum-scale=1')
un('<style>\n:root{','<style>\n@font-face{font-family:"Hanken Grotesk";font-weight:100 900;font-display:block;src:url(police.woff2) format("woff2")}\n:root{')
# le son passe même en mode silencieux, et repart proprement après un retour dans le jeu
un("function wake() { try {","function wake() { try { if (navigator.audioSession) navigator.audioSession.type = 'playback';")
un("if (document.hidden) pause(); else awake(); });","if (document.hidden) { pause(); if (AC) { AC.close().catch(() => {}); AC = null; } } else awake(); });")
un("const hot = window.claude?.hot;\nhot?.snapshot?.(() => ({ G }));\nif (hot?.ready) hot.ready(boot); else boot(hot?.data);","boot();\nif ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').then(r => {\n  /* cherche une nouvelle version au lancement et à chaque retour dans le jeu */\n  const look = () => { if (!document.hidden) r.update().catch(() => {}); };\n  look(); document.addEventListener('visibilitychange', look);\n}).catch(() => {});\nnavigator.storage?.persist?.().catch(() => {});")
(app/'index.html').write_text(h)
(app/'manifest.webmanifest').write_text(json.dumps({"name":"Chevrons","short_name":"Chevrons","lang":"fr","id":"./","start_url":"./","scope":"./","display":"standalone","orientation":"landscape","background_color":"#E7EBE9","theme_color":"#E7EBE9","icons":[{"src":f"icones/{s}.png","sizes":f"{s}x{s}","type":"image/png","purpose":"any"} for s in(192,512)]},ensure_ascii=False,indent=1))
import cairosvg
for s in(180,192,512): cairosvg.svg2png(ICONES[choix].encode(),write_to=str(app/f'icones/{s}.png'),output_width=s,output_height=s)
fichiers=['./','manifest.webmanifest','police.woff2']+[f'icones/{s}.png' for s in(180,192,512)]
v=hashlib.sha256(b''.join((app/(f if f!='./' else 'index.html')).read_bytes() for f in fichiers)).hexdigest()[:10]
(app/'sw.js').write_text((ici/'sw.modele.js').read_text().replace('%VERSION%',v).replace('%FICHIERS%',json.dumps(fichiers)))
print('version',v)
