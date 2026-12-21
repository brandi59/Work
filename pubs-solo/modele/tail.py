from decor import *
html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}
#rBg,#rF,#chars{{transform-origin:0 0}}
#snow,#dust{{position:absolute;left:0;top:0;pointer-events:none}}
#grain{{position:absolute;left:0;top:0;width:1080px;height:1920px;mix-blend-mode:overlay;opacity:.12;pointer-events:none}}
#grade{{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}}
#tz{{transform-origin:0 0;width:300px;height:262px;border-radius:26px;overflow:hidden;border:8px solid #fff;box-shadow:0 14px 30px rgba(0,0,0,.45);background:#fff}}
#tz img{{width:100%;height:100%;object-fit:cover}}#tz .lb{{position:absolute;left:0;right:0;bottom:0;background:#fe2c55;color:#fff;font-family:M;font-weight:900;font-size:28px;text-align:center;padding:4px 0}}
#phone{{transform-origin:0 0;width:230px;height:420px;border-radius:34px;background:#111;border:8px solid #222;box-shadow:0 16px 30px rgba(0,0,0,.5);overflow:hidden}}
#phone img{{position:absolute;left:0;top:40px;width:100%;height:220px;object-fit:cover;background:#fff}}
#phone .p{{position:absolute;left:0;right:0;top:270px;text-align:center;font-family:Anton;font-size:48px;color:#fff}}#phone .s{{position:absolute;left:0;right:0;top:340px;text-align:center;font-family:M;font-weight:900;font-size:20px;color:#3ad07a}}
#zl,#zr{{width:600px;height:2000px;top:-40px;background:repeating-linear-gradient(0deg,#e8782a 0 60px,#d8681e 60px 64px);box-shadow:0 0 60px rgba(0,0,0,.6)}}#zl{{border-right:14px solid #3a3a3a}}#zr{{border-left:14px solid #3a3a3a}}
#zpull{{width:40px;height:90px;background:#c0c0c8;border:5px solid #333;border-radius:12px}}
#door2{{transform-origin:50% 50%}}#sandbig{{transform-origin:50% 50%}}
#p33{{font-family:Anton;font-size:70px;color:#2a1a14;background:#fff;border:6px solid #2a1a14;border-radius:24px;padding:6px 26px;transform-origin:0 0;white-space:nowrap}}
#p27{{font-family:Anton;font-size:92px;color:#c8102e;background:#ffd60a;border:6px solid #2a1a14;border-radius:26px;padding:6px 30px;transform-origin:0 0;white-space:nowrap;box-shadow:0 14px 30px rgba(0,0,0,.45)}}#p27 small{{display:block;font-family:M;font-weight:900;font-size:28px;color:#2a1a14;text-align:center;margin-top:-8px}}
.bub{{transform-origin:0 100%}}
.bub .bin{{position:relative;background:#fff;border:6px solid #2a1a14;border-radius:50px;padding:12px 28px;font-family:M;font-weight:900;font-size:46px;color:#111;white-space:nowrap;box-shadow:0 10px 24px rgba(0,0,0,.35)}}
#spk{{font-family:M;font-weight:900;font-size:34px;color:#fff;padding:8px 22px;border-radius:30px;white-space:nowrap;border:4px solid #000}}
.acc{{transform-origin:50% 50%;filter:drop-shadow(0 12px 14px rgba(0,0,0,.4)) drop-shadow(0 0 3px #fff)}}
</style><script src="env.js"></script></head><body><div id="stage">
<div class="layer" id="scene">
{room}
<div class="layer" id="chars">

<div class="layer" id="charL"><svg width="1080" height="1920" viewBox="0 0 1080 1920">{guy}</svg></div>
<div class="layer" id="charG" style="display:none"><svg width="1080" height="1920" viewBox="0 0 1080 1920">{girl}</svg></div>
<div class="layer" id="hearts"></div>

<svg id="PSRC" width="0" height="0" style="position:absolute"><g id="SSAND">{SAND}</g><g id="SPUMP">{PUMP}</g><g id="SSER">{SER}</g></svg>
<canvas id="steamc" width="1080" height="1920" style="position:absolute;left:0;top:0"></canvas>
</div>
{fg}
</div>
<canvas id="dust" width="1080" height="1920"></canvas>

<canvas id="swirl" width="540" height="960" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>
<canvas id="mist" width="540" height="960" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>
<div id="grade"></div>
<div class="abs tt red" id="h0" style="font-size:76px">Grosse merde 😤</div>
<div class="abs chip" id="c0" style="font-size:44px"><div class="i" style="background:#fff0c0">🦁</div>Cheveux en pétard</div>
<div class="abs chip" id="c1" style="font-size:44px"><div class="i" style="background:#ffe0e0">🤬</div>Et c'est toi qu'on engueule</div>
<div class="abs" id="tz"><img src="assets/photo.jpg"><div class="lb">💗 Landot</div></div>
<div class="abs chip" id="k0" style="font-size:40px"><div class="i" style="background:#e8f0ff">✅</div>Boutique officielle Landot</div>
<div class="abs chip" id="k1" style="font-size:40px"><div class="i" style="background:#ffe0ec">🪮</div>Tu brosses, ça lisse</div>
<div class="abs chip" id="k2" style="font-size:40px"><div class="i" style="background:#fff0c0">🌡️</div>Chaleur réglable à l'écran</div>
<div class="abs chip" id="k3" style="font-size:40px"><div class="i" style="background:#e0f5e8"><img src="assets/gant.png" style="height:44px"></div>Gant + pinces + pochette</div>
<div class="abs" id="p33">Prix affiché dès 42,99 €</div>
<div class="abs" id="p27">36,99 €<small>avec les coupons</small></div>
<div class="abs chip" id="k6" style="font-size:40px"><div class="i" style="background:#e0f5e8">🚚</div>Livraison gratuite</div>
<div class="abs tt" id="link" style="font-size:66px">Le lien est en bas 👇</div>
<div class="abs" id="bar"><div class="in"><div class="cart">🛒<div id="ripple"></div></div><div class="tx">Brosse lissante Landot<small>dès 36,99 € avec coupons · livraison gratuite</small></div><div class="buy">Acheter</div></div></div>
<div class="abs" id="finger">👆</div>
<div class="abs acc" id="acc0"><img src="assets/gant.png" style="width:190px"></div>
<div class="abs acc" id="acc1"><img src="assets/pinces.png" style="width:230px"></div>
<div class="abs acc" id="acc2"><img src="assets/pochette.png" style="width:120px"></div>
<canvas id="cv" width="1080" height="1920"></canvas>
<div class="abs" id="flash"></div>
<canvas id="grain" width="540" height="960"></canvas>
<div class="abs" id="spk">👩 ELLE</div>
<div class="abs" id="subs"></div>
<div class="abs disc">Prix affiché dès 42,99 € ; dès 36,99 € avec coupons constaté le 21/12, selon éligibilité, susceptible d’évoluer. Livraison gratuite estimée 24–27 déc. selon la fiche. Lien affilié TikTok Shop.</div>
</div><script src="anim.js"></script></body></html>'''
open('ad.html','w').write(html)
print(len(html))
