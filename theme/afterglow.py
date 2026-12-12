"""Render the layered vector illustration used by the desktop and greeter."""
from random import Random
from math import sin,cos
r=Random(918)
print('''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="3840" height="2160" viewBox="0 0 1920 1080">
<defs>
<linearGradient id="sky" x2="0" y2="1">
 <stop stop-color="#181836"/><stop offset=".29" stop-color="#514478"/><stop offset=".54" stop-color="#bb6f9e"/><stop offset=".7" stop-color="#ffacb3"/><stop offset=".84" stop-color="#ffc897"/><stop offset="1" stop-color="#f598a4"/>
</linearGradient>
<linearGradient id="water" x2="0" y2="1"><stop stop-color="#ec92a8"/><stop offset=".46" stop-color="#844d83"/><stop offset="1" stop-color="#392953"/></linearGradient>
<linearGradient id="cloud" x2="0" y2="1"><stop stop-color="#f493b6" stop-opacity=".06"/><stop offset="1" stop-color="#ffd4bc" stop-opacity=".74"/></linearGradient>
<linearGradient id="moon" x2="0" y2="1"><stop stop-color="#fff5e3"/><stop offset="1" stop-color="#ffb5af"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#ffbdad" stop-opacity=".65"/><stop offset="1" stop-color="#ff899e" stop-opacity="0"/></radialGradient>
<radialGradient id="shine"><stop stop-color="#ffe4c5"/><stop offset=".24" stop-color="#ffa799" stop-opacity=".6"/><stop offset="1" stop-color="#ff859a" stop-opacity="0"/></radialGradient>
<path id="star" d="M0 -12Q1 -1 8 0Q1 1 0 12Q-1 1 -8 0Q-1 -1 0 -12" fill="#fff3df"/>
<path id="petal" d="M0 0Q-13 -6 -9 -19L-5 -16L-4 -21Q6 -16 0 0" fill="#ffb0ca"/>
<path id="bloom" d="M0 0C-31 -6 -24 -33 -7 -28Q3 -44 15 -26Q35 -27 23 -6Q34 10 11 12Q-2 29 -12 10Q-29 10 -24 -4Z"/>
</defs>
<path d="M0 0H1920V812H0Z" fill="url(#sky)"/>
<circle cx="1200" cy="391" r="528" fill="url(#glow)"/>''')
for i in range(365):
    x,y=r.randrange(1920),r.randrange(590)
    print(f'<circle cx="{x}" cy="{y}" r="{r.uniform(.4,1.9):.1f}" fill="#ffeddd" opacity="{r.uniform(.2,.94):.2f}"/>')
    if i%18==0:print(f'<use xlink:href="#star" transform="translate({x} {y}) scale(.6)"/>')
print('''<g fill="none" stroke="#ffe8da" opacity=".34">
<circle cx="1200" cy="391" r="192"/><circle cx="1200" cy="391" r="199" stroke-dasharray="2 13"/>
<path d="M285 405L722 154L652 199Z" fill="#fff3df" stroke="none" opacity=".56"/>
</g>
<circle cx="1200" cy="391" r="156" fill="url(#moon)"/>
<use xlink:href="#star" x="1200" y="199"/><use xlink:href="#star" x="1008" y="391"/>
<use xlink:href="#star" x="1392" y="391"/>
<circle cx="722" cy="154" r="20" fill="url(#shine)"/>''')
for x,y,k in [(0,423,1.1),(410,507,.8),(1234,455,1.15),(1506,340,.89),(760,555,.69),(1320,580,1.5),(120,300,.54)]:
    print(f'<g transform="translate({x} {y}) scale({k})"><path d="M-200 35Q-50 30 5 16Q33 -1 76 6Q106 -23 154 -15Q200 -86 274 -53Q335 -115 388 -34Q459 -29 480 8L706 29L322 41Z" fill="url(#cloud)"/><path d="M-120 36L484 33L322 41Z" fill="#ffe1ce" opacity=".65"/></g>')
for j,(base,col) in enumerate([(646,'#b86a96'),(698,'#834f83'),(740,'#593f73')]):
    print(f'<path fill="{col}" d="M0 790')
    for x in range(0,1940,16):
        y=base+25*sin(x/81+j*5)+28*cos(x/170+j*3)-abs(x-1120)*.087+r.randrange(9)
        print(f'L{x} {y:.1f}')
    print('V804H0Z"/>')
print('<path d="M0 755H1920V1080H0Z" fill="url(#water)"/>')
for i in range(740):
    x,y=r.randrange(1920),r.randrange(755,1080)
    color='#ffceba' if abs(x-1200)<r.randrange(60,233) else r.choice(['#613b72','#ffb8bf'])
    print(f'<rect x="{x}" y="{y}" width="{r.randrange(4,110)}" height="{r.randrange(1,4)}" opacity="{r.uniform(.1,.6):.2f}" fill="{color}"/>')
for j,(base,col) in enumerate([(761,'#593662'),(799,'#37294f'),(848,'#251f40')]):
    x=-20
    while x<1920:
        w=r.randrange(18,65)
        ht=r.randrange(17,92)
        y=int(base-ht-abs(1190-x)*.095) if j==0 else int(base-ht-abs(1160-x)*.12)
        if abs(x-1190)<j*228+135:
            x+=w
            continue
        print(f'<path fill="{col}" d="M{x} {base}V{y}h{w//4}v-6h{w//2}v6H{x+w}V{base}Z"/>')
        for wx in range(x+4,x+w-4,9):
            for wy in range(y+5,base-3,10):
                if r.random()>.33:continue
                c=r.choice(['#ffcc9b','#ffcabb','#f387a2','#ac79ae'])
                print(f'<rect x="{wx}" y="{wy}" width="5" height="3" fill="{c}" opacity=".79"/>')
        x+=w
print('''<g stroke="#342343" stroke-width="5" fill="none">
<path d="M574 732L646 404L716 732M592 636H699M615 537H676M624 505H668M646 405V323M635 405H658M633 394H659"/>
<path stroke-width="3" d="M599 622L675 538H617L691 620M592 637L704 695H583L699 637M625 500L658 442H636L666 500"/>
<path stroke="#ff9d9a" d="M626 491H666M610 547H682M599 612H691"/>
</g><circle cx="646" cy="322" r="20" fill="url(#shine)"/><circle cx="646" cy="322" r="3" fill="white"/>
<g fill="#19182f"><path d="M0 0H1920V28H0ZM0 0H68V1080H0ZM1850 0H1920V1080H1850ZM0 930H1920V1080H0ZM366 0H390V958H366ZM1598 0H1622V958H1598Z"/>
<path d="M0 899H1920V919H0Z"/></g>
<path d="M0 900H1920M0 932H1920M391 0V899M1597 0V899" stroke="#e596aa" stroke-width="3" opacity=".6"/>
<path fill="none" stroke="#211934" stroke-width="6" d="M-50 20Q508 325 990 -33Q1470 249 1960 18"/>
''')
for x in range(0,1920,96):
    t=(x+50)/1040 if x<990 else (x-990)/970
    y=20*(1-t)**2+650*t*(1-t)-33*t*t if x<990 else -33*(1-t)**2+498*t*(1-t)+18*t*t
    print(f'<g transform="translate({x} {y:.1f})"><circle r="50" fill="url(#shine)"/><path fill="#292039" d="M-6 0H6V12H-6Z"/><ellipse cy="15" rx="6" ry="9" fill="#fff1cd"/></g>')
for i in range(420):
    side=r.choice([0,1920])
    x=abs(r.gauss(0,160))
    y=abs(r.gauss(0,max(8,185-x*.48)))
    c=r.choice(['#462348','#69325a','#9f416e','#d36791','#f89eb2']) if i>230 else '#392045'
    print(f'<use xlink:href="#bloom" fill="{c}" transform="translate({abs(side-x):.0f} {y:.0f}) rotate({r.randrange(360)}) scale({r.uniform(.24,1.22):.2f})"/>')
for i in range(52):
    print(f'<use xlink:href="#petal" transform="translate({r.randrange(1900)} {r.randrange(965)}) rotate({r.randrange(360)}) scale({r.uniform(.25,.97):.2f})" opacity=".78"/>')
print('''<path fill="#c27793" d="M520 950L792 935L1069 949L1121 994L824 1019L462 990Z"/>
<path fill="#ffd7cc" d="M530 937Q690 903 791 949Q897 906 1054 928L1101 981Q930 961 810 1005Q661 952 480 980Z"/>
<path stroke="#e19a9e" stroke-width="3" fill="none" d="M791 949L810 1005M547 944Q654 928 761 954M536 954Q660 937 765 966M864 955Q949 932 1036 943M870 967Q966 946 1046 954"/>
<path fill="#ad365f" d="M835 936L857 930L889 1026L873 1016L866 1034Z"/>
<path fill="#ad6680" d="M1245 844H1382Q1380 954 1353 954H1270Q1247 950 1245 844Z"/>
<path fill="none" stroke="#ad6680" stroke-width="14" d="M1376 859C1449 839 1431 927 1371 921"/>
<ellipse cx="1313" cy="844" rx="69" ry="12" fill="#fcb7c0"/><ellipse cx="1313" cy="846" rx="61" ry="8" fill="#713959"/>
<path fill="#ffe2d6" d="M1313 918L1293 897C1283 881 1304 874 1313 889C1322 874 1342 881 1333 897Z"/>
</svg>''')
