from pathlib import Path
import sys
root = Path(sys.argv[1])/'usr/share/icons/Petal'
icons = root/'scalable/apps'
icons.mkdir(parents=True,exist_ok=True)
(root/'index.theme').write_text("""[Icon Theme]
Name=Petal
Comment=Rose application icons with Papirus fallbacks
Inherits=Papirus-Light,Papirus,breeze,hicolor
Directories=scalable/apps,scalable/places
[scalable/apps]
Size=64
Type=Scalable
MinSize=16
MaxSize=512
Context=Applications
[scalable/places]
Size=64
Type=Scalable
MinSize=16
MaxSize=512
Context=Places
""")
paths = {
'control': 'M14 15h15v14H14zM35 15h15v14H35zM14 35h15v14H14zM35 35h15v14H35z',
'settings': 'M14 20h36M14 32h36M14 44h36M23 16v8M40 28v8M29 40v8',
'ai': 'M13 16h38v27H30L19 51v-8h-6zM32 20q0 10 10 10-10 0-10 10 0-10-10-10 10 0 10-10Z',
'store': 'M16 24h32l3 26H13zM24 28v-6a8 8 0 0 1 16 0v6',
'marketplace': 'M13 29l8-14h22l8 14-19 22zM13 29h38M31 16l-7 13 8 21 8-21-7-13',
'diagnostics':'M11 33h11l6-17 8 32 6-15h11',
'install':'M32 12v25M22 28l10 10 10-10M14 39v10h36V39',
'welcome':'M32 50L15 33C2 15 24 6 32 22 40 6 62 15 49 33Z'}
for i,(name,path) in enumerate(paths.items()):
    shade=['#ba346d','#744475','#a63a88','#b44160','#875488','#564477','#a12b59','#ce476d'][i]
    (icons/f'natsuki-{name}.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
    <defs><linearGradient id="a" x2="0.5" y2="1"><stop stop-color="#ff94b6"/><stop offset="1" stop-color="{shade}"/></linearGradient></defs>
    <rect x="2" y="2" width="60" height="60" rx="17" fill="url(#a)"/>
    <path d="{path}" fill="none" stroke="#fff9f9" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>""")
places = root/'scalable/places'
places.mkdir(exist_ok=True)
for name in ['folder','folder-open','folder-home','user-home','folder-documents','folder-download','folder-pictures','folder-music','folder-videos','folder-desktop']:
    symbol={'folder-download':'M32 28v15m-6-6 6 6 6-6','folder-documents':'M25 31h14M25 37h14M25 43h8','user-home':'M24 36l8-8 8 8v7H24Z','folder-pictures':'M22 43l9-10 5 5 4-4 5 9Z'}.get(name,paths['welcome'])
    transform='translate(19 23) scale(.4)' if symbol==paths['welcome'] else ''
    (places/f'{name}.svg').write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
    <path d="M3 16Q3 10 9 10H24L31 16H55Q61 16 61 22V48Q61 54 55 54H9Q3 54 3 48Z" fill="#af3568"/>
    <rect x="7" y="19" width="50" height="22" rx="4" fill="#fff0ef"/>
    <rect x="3" y="22" width="58" height="32" rx="6" fill="#ed7ca2"/>
    <path d="{symbol}" transform="{transform}" stroke="#fff6f6" stroke-width="3" fill="none" stroke-linejoin="round"/></svg>""")
# KDE requests canonical folder names before falling back to the base theme.
for alias,name in [('folder-downloads','folder-download'),('folder-documents-symbolic','folder-documents'),('folder-images','folder-pictures'),('folder-video','folder-videos')]:
    (places/f'{alias}.svg').write_text((places/f'{name}.svg').read_text())
