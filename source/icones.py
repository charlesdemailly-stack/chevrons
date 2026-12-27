"""Icônes de Chevrons, en trois versions. Rend les SVG ; la conversion en PNG se fait dans construire.py."""
BOIS='#E9D6B4';RAIN='#CDB283';B='#1F4E5F';R='#B5432E';C='#F7EFE0'
def fond(x,y): return f'<rect width="512" height="512" fill="{BOIS}"/><g stroke="#C8A66F" stroke-width="3" opacity=".38" fill="none"><path d="M-10 70C140 40 330 104 530 62M-10 452C160 426 350 484 530 446"/></g><path stroke="{RAIN}" stroke-width="14" d="M{x} 0V512M0 {y}H512"/>'
def pion(x,y,r,col,d,double=False):
    k=r/100; ch='M-42 21L0 -21L42 21' if not double else 'M-42 0L0 -42L42 0M-42 44L0 2L42 44'
    return f'<circle cx="{x}" cy="{y+r*.09}" r="{r}" fill="#5A3F1C" opacity=".24"/><circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/><path d="{ch}" transform="translate({x} {y}) rotate({d}) scale({k})" fill="none" stroke="{C}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>'
S=lambda x:f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">{x}</svg>'
ICONES={'1':S(fond(256,256)+pion(256,256,164,B,0,True)),
 '2':S(fond(164,164)+f'<path stroke="{RAIN}" stroke-width="14" d="M348 0V512M0 348H512"/>'+pion(164,348,96,B,0)+pion(348,164,96,R,-90)),
 '3':S(f'<rect width="512" height="512" fill="{B}"/><path d="M116 250L256 110L396 250M116 402L256 262L396 402" fill="none" stroke="{C}" stroke-width="54" stroke-linecap="round" stroke-linejoin="round"/>')}
