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
guy=ch; girl=suf(make_girl(ch),'_g')
rnd=random.uniform
