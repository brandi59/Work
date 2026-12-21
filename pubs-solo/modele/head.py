import re, random, math
random.seed(91)
R=open('/home/user/Work/pubs-dialogue/modele/base_personnages.html').read()
css=R[R.index('<style>')+7:R.index('</style>')]
ci=R.index('<div class="layer" id="charL"><svg width="1080" height="1920" viewBox="0 0 1080 1920">')
cj=R.index('<!-- ================= SCENE 3')
ch=R[ci:cj]; ch=ch[ch.index('<defs>'):]; ch=ch[:ch.index('<g id="fly">')]
def suf(s,x):
    s=re.sub(r'id="([A-Za-z0-9]+)"',lambda m:f'id="{m.group(1)}{x}"',s)
    s=re.sub(r'url\(#([A-Za-z0-9]+)\)',lambda m:f'url(#{m.group(1)}{x})',s)
    return s
from girl import make_girl
girl=suf(make_girl(ch),'_g')
i=ch.index('<!-- legs -->');j=ch.index('<!-- torso');ch=ch[:i]+'<g id="legs"></g>'+ch[j:]
ch=ch.replace('<g id="curls"','''<clipPath id="hsClip"><rect id="hsRect" x="370" y="280" width="340" height="0"/></clipPath><g id="hairS" clip-path="url(#hsClip)">
<path d="M410 600 C396 470 420 330 540 306 C660 330 684 470 670 600 L644 600 C646 520 640 470 622 446 C590 430 560 440 520 452 C486 462 462 478 446 500 C440 530 438 560 436 600Z" fill="url(#hr)" stroke="#120a04" stroke-width="4"/>
<path d="M446 500 C470 430 540 400 640 430 C600 400 520 392 470 420 C450 440 444 470 446 500Z" fill="#2a1608" opacity=".55"/>
<path d="M452 380 C500 340 580 336 628 372" stroke="#f6e0c0" stroke-width="12" fill="none" opacity=".45" stroke-linecap="round"/>
<path d="M430 420 C428 480 430 540 432 590 M652 420 C654 480 652 540 652 590 M480 340 C500 380 520 420 540 446 M560 330 C590 370 610 400 622 440" stroke="#4a2a14" stroke-width="3" fill="none" opacity=".7"/>
<path id="glint" d="M470 360 L500 352 L540 440 L510 446Z" fill="#fff" opacity="0"/></g>
'''+'<g id="curls"',1)
guy=ch
rnd=random.uniform
