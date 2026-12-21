def rep(g,a,b,n=1):
    assert g.count(a)==n,(a[:60],g.count(a));return g.replace(a,b)
def cut(g,a,b,new):
    i=g.index(a);j=g.index(b,i);return g[:i]+new+g[j:]
def make_girl(g):
    g=rep(g,'<defs>','''<defs>
  <pattern id="knit" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="#f4a3bd"/><path d="M10 0 V40 M30 0 V40" stroke="#e488a5" stroke-width="7"/><path d="M0 10 q5 6 10 0 q5 6 10 0 q5 6 10 0 q5 6 10 0" stroke="#ffc4d6" stroke-width="2" fill="none" opacity=".7"/></pattern>
  <linearGradient id="hrG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8a4a22"/><stop offset=".5" stop-color="#5a2a12"/><stop offset="1" stop-color="#3a1608"/></linearGradient>
  <linearGradient id="skirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3a7a"/><stop offset="1" stop-color="#3a2456"/></linearGradient>''')
    g=cut(g,'<!-- legs -->','<!-- torso','''<!-- legs -->
  <path d="M452 1500 C 448 1700, 455 1850, 460 1960 L 525 1960 C 528 1850, 530 1700, 532 1500Z M548 1500 C 550 1700, 552 1850, 555 1960 L 620 1960 C 625 1850, 632 1700, 628 1500Z" fill="#3a2a3e" stroke="#1a1020" stroke-width="5"/>
  <path d="M470 1560 q -4 160 6 380 M600 1560 q 6 160 -2 380" stroke="#5a4a5e" stroke-width="5" fill="none" opacity=".7"/>
  ''')
    g=cut(g,'<g id="torso">','<!-- neck -->','''<g id="torso">
   <path d="M432 800 C 400 830, 398 960, 440 1090 C 456 1150, 446 1240, 436 1330 L 644 1330 C 634 1240, 624 1150, 640 1090 C 682 960, 680 830, 648 800 C 600 784, 480 784, 432 800Z" fill="url(#knit)" stroke="#2a1a14" stroke-width="5"/>
   <path d="M452 985 C 480 1010, 600 1010, 628 985" stroke="#d07090" stroke-width="5" fill="none" opacity=".6"/>
   <path d="M440 1090 C 500 1110, 580 1110, 640 1090" stroke="#d07090" stroke-width="4" fill="none" opacity=".5"/>
   <path d="M500 800 Q 540 860 580 800" fill="#f6c7a0" stroke="#2a1a14" stroke-width="5"/>
   <path d="M496 798 Q 540 870 584 798" fill="none" stroke="#ffd0e0" stroke-width="10"/>
   <circle cx="540" cy="842" r="9" fill="#f2c14e" stroke="#a07a20" stroke-width="3"/><path d="M505 812 Q 540 850 575 812" stroke="#f2c14e" stroke-width="3" fill="none"/>
   <path d="M436 1320 L 644 1320 L 712 1540 Q 540 1580 368 1540Z" fill="url(#skirt)" stroke="#1a1030" stroke-width="5"/>
   <path d="M470 1330 L 440 1550 M510 1330 L 500 1562 M570 1330 L 580 1562 M610 1330 L 640 1550" stroke="#2a1a44" stroke-width="4" opacity=".7"/>
   <rect x="432" y="1306" width="216" height="26" rx="8" fill="#3a2456" stroke="#1a1030" stroke-width="4"/>
   <rect x="400" y="800" width="280" height="540" fill="url(#shade)" opacity=".7"/>
  </g>
  ''')
    g=rep(g,'<path d="M500 690 L500 800 Q 540 830 580 800 L580 690Z"','<path d="M508 690 L508 800 Q 540 826 572 800 L572 690Z"')
    g=rep(g,'M425 520 C 420 420, 470 380, 540 380 C 610 380, 660 420, 655 520 C 655 620, 630 680, 585 712 C 560 728, 520 728, 495 712 C 450 680, 425 620, 425 520Z',
     'M432 515 C 428 420, 474 386, 540 386 C 606 386, 652 420, 648 515 C 648 606, 620 664, 578 698 C 560 712, 520 712, 502 698 C 460 664, 432 606, 432 515Z')
    g=cut(g,'<path d="M470 640 C 490 715','<!-- hair: curly top -->','')
    g=cut(g,'<!-- hair: curly top -->','<!-- brows -->','''<g id="fhair" fill="url(#hrG)" stroke="#2a0e04" stroke-width="4">
    <path d="M430 512 C 424 396, 500 350, 572 358 C 636 366, 668 424, 652 512 C 640 470, 616 444, 586 430 C 556 474, 496 500, 430 512Z"/>
    <path d="M432 470 C 404 560, 414 660, 440 750 C 452 812, 436 890, 414 950 C 470 912, 494 826, 482 744 C 468 652, 462 560, 474 482Z"/>
    <path d="M648 470 C 676 560, 666 660, 640 750 C 628 812, 644 890, 666 950 C 610 912, 586 826, 598 744 C 612 652, 618 560, 606 482Z"/>
   </g>
   <g stroke="#b8784a" stroke-width="4" fill="none" opacity=".75" stroke-linecap="round"><path d="M470 420 C 510 395, 560 388, 610 404"/><path d="M450 470 C 490 440, 530 428, 570 425"/><path d="M445 560 C 432 640, 440 720, 455 790"/><path d="M635 560 C 648 640, 640 720, 625 790"/></g>
   ''')
    g=rep(g,'d="M462 488 Q 492 472 522 484" stroke="#1a0e06" stroke-width="13"','d="M464 486 Q 492 462 524 478" stroke="#3a1a0a" stroke-width="7"')
    g=rep(g,'d="M558 484 Q 588 472 618 488" stroke="#1a0e06" stroke-width="13"','d="M556 478 Q 588 462 616 486" stroke="#3a1a0a" stroke-width="7"')
    g=rep(g,'<g id="eyes">','''<ellipse cx="490" cy="518" rx="40" ry="18" fill="#c87aa8" opacity=".45"/><ellipse cx="590" cy="518" rx="40" ry="18" fill="#c87aa8" opacity=".45"/>
   <g transform="translate(540 530) scale(1.15) translate(-540 -530)"><g id="eyes">''')
    g=rep(g,'<g id="lids"','''<g stroke="#120806" stroke-width="7" fill="none" stroke-linecap="round"><path d="M528 526 Q 492 494 458 528 L 442 514"/><path d="M552 526 Q 588 494 622 528 L 638 514"/></g>
   <g stroke="#120806" stroke-width="4" stroke-linecap="round"><path d="M466 516 l-10 -12 M478 508 l-6 -14 M492 504 l-1 -15 M506 506 l4 -14"/><path d="M614 516 l10 -12 M602 508 l6 -14 M588 504 l1 -15 M574 506 l-4 -14"/></g></g>
   <g id="lids"''')
    g=rep(g,'d="M540 540 Q 532 580 522 592 Q 540 606 560 592" stroke="#b8784e" stroke-width="6"','d="M543 560 Q 538 580 532 586 Q 543 594 553 587" stroke="#c4866a" stroke-width="5"')
    g=rep(g,'d="M546 548 Q 552 572 556 584" stroke="#ffe0c8" stroke-width="5"','d="M546 562 Q 549 574 550 580" stroke="#ffe8d8" stroke-width="4"')
    g=rep(g,'fill="#f08080" opacity=".35"/><ellipse id="chR"','fill="#ff7a9a" opacity=".45"/><ellipse id="chR"')
    g=rep(g,'cx="612" cy="605" rx="30" ry="15" fill="#f08080"','cx="612" cy="605" rx="30" ry="15" fill="#ff7a9a"')
    g=rep(g,'<path id="mOut" d="" fill="#5a1418" stroke="#2a0a0a" stroke-width="5"/>','<path id="mOut" d="" fill="#7a1a2a" stroke="#c23a58" stroke-width="7"/>')
    g=rep(g,'<!-- mouth (lipsync) -->','<circle cx="424" cy="612" r="10" fill="#f2c14e" stroke="#a07a20" stroke-width="3"/><circle cx="656" cy="612" r="10" fill="#f2c14e" stroke="#a07a20" stroke-width="3"/>\n   <!-- mouth (lipsync) -->')
    g=rep(g,'<g id="head">','''<g id="head">
   <g id="bhair"><path d="M402 520 C 386 366, 468 314, 545 316 C 626 318, 696 376, 678 520 C 694 640, 724 770, 716 900 C 712 990, 682 1046, 636 1056 C 648 992, 638 930, 618 890 L 462 890 C 442 930, 432 992, 444 1056 C 398 1046, 368 990, 364 900 C 356 770, 386 640, 402 520Z" fill="url(#hrG)" stroke="#2a0e04" stroke-width="5"/>
   <path d="M396 640 C 380 760, 392 900, 420 1010 M684 640 C 700 760, 688 900, 660 1010" stroke="#b8784a" stroke-width="4" fill="none" opacity=".6"/></g>''')
    for side,tr,newtr in [('R','translate(410 830)','translate(438 836) scale(0.86)'),('L','translate(670 830) scale(-1 1)','translate(642 836) scale(-0.86 0.86)')]:
        g=rep(g,f'<g id="arm{side}" transform="{tr}">',f'<g id="arm{side}" transform="{newtr}">')
    g=rep(g,'fill="url(#flan)" stroke="#2a1a14" stroke-width="5"/>\n    <g id="aR2"','fill="url(#knit)" stroke="#2a1a14" stroke-width="5"/>\n    <g id="aR2"')
    g=rep(g,'fill="url(#flan)" stroke="#2a1a14" stroke-width="5"/>\n    <g id="aL2"','fill="url(#knit)" stroke="#2a1a14" stroke-width="5"/>\n    <g id="aL2"')
    g=rep(g,'M-46 -10 C -50 80, -44 170, -36 245 L 36 245 C 44 170, 48 80, 44 -10 C 30 -40, -30 -40, -46 -10Z','M-40 -10 C -44 80, -40 170, -34 245 L 34 245 C 40 170, 42 80, 38 -10 C 26 -36, -26 -36, -40 -10Z',2)
    g=rep(g,'<rect x="-40" y="-14" width="80" height="34" rx="14" fill="#8a2028"','<rect x="-36" y="-14" width="72" height="30" rx="14" fill="#e488a5"',2)
    g=rep(g,'M-32 14 C -34 90, -30 160, -26 210 L 26 210 C 30 160, 34 90, 32 14Z','M-27 12 C -29 90, -25 160, -21 210 L 21 210 C 25 160, 29 90, 27 12Z',2)
    return g
