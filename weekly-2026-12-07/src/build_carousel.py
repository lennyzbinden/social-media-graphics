# Mon 12/7 carousel: studio market-update template (template-market-update.html + bg8-mu2.jpg), 1080x1080,
# rendered with headless Chrome like /workspace/social-graphics/reviews/render.py
import subprocess, html, os
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(D)
CSS=open(f"{D}/template-market-update.html").read().split("<style>")[1].split("</style>")[0]
EXTRA="""
.main{top:286px}
.cnt{position:absolute;right:56px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:flex-end;font-family:'Poppins';text-align:right}
.cnt .pg{font-size:22px;font-weight:600;color:#999}.cnt .sw{font-size:20px;font-weight:600;color:#A02021;margin-top:2px}
.big{font-family:'Poppins';font-weight:700;font-size:104px;line-height:1.02;color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.7)}
.bl{font-size:27px;font-weight:600;color:#fff;margin-top:6px;text-shadow:0 2px 6px rgba(0,0,0,.7)}
.sub{font-size:23px;font-weight:500;color:rgba(255,255,255,.85);margin-top:8px;text-shadow:0 2px 6px rgba(0,0,0,.7)}
.panel.one{padding:30px 28px 26px}
.grid.c2x .st{padding:14px 10px}.grid.c2x .st:first-child{border-right:1px solid rgba(255,255,255,.18)}
.v.vx{font-size:60px}.lb.lx{font-size:22px}
.save{display:inline-block;margin-top:34px;background:#A02021;color:#fff;font-family:'Poppins';font-weight:600;font-size:30px;padding:14px 46px;border-radius:40px;box-shadow:0 6px 18px rgba(0,0,0,.4)}
h1.cov{font-size:62px;line-height:1.1}
.edge{font-family:'Poppins';font-weight:700;font-size:62px;color:#fff;margin-top:4px;text-shadow:0 2px 12px rgba(0,0,0,.6)}.edge span{color:#E0383A}
.lede{font-size:25px;font-weight:500;color:rgba(255,255,255,.9);margin-top:22px;line-height:1.4;text-shadow:0 2px 6px rgba(0,0,0,.8)}
.tips{text-align:left;padding:4px 10px}.tip{display:flex;gap:18px;align-items:center;padding:13px 0}.tip+.tip{border-top:1px solid rgba(255,255,255,.18)}
.tip b{flex:none;width:46px;height:46px;border-radius:50%;background:#A02021;color:#fff;font-family:'Poppins';font-size:24px;display:flex;align-items:center;justify-content:center}
.tip span{font-size:25px;font-weight:600;color:#fff;line-height:1.3;text-shadow:0 2px 6px rgba(0,0,0,.7)}
.cta{display:inline-block;margin-top:22px;background:#A02021;color:#fff;font-family:'Poppins';font-weight:600;font-size:30px;padding:13px 50px;border-radius:40px;box-shadow:0 6px 18px rgba(0,0,0,.4)}
.ask{font-size:20px;font-style:italic;color:rgba(255,255,255,.85);margin-top:14px;text-shadow:0 2px 6px rgba(0,0,0,.8)}
"""
SRC="Las Vegas REALTORS®, October 2026"
def page(n, inner, counter=True):
    cnt=f'<div class="cnt"><div class="pg">{n} / 6</div><div class="sw">{"Swipe ›" if n<6 else "Save this"}</div></div>' if counter else ''
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body><div class="shade"></div>
<div class="poster"><div class="pc">EXPERIENCE<br>MATTERS.</div><div class="pd"></div><div class="ps">Who You Work With<br>Matters More.</div></div>
<div class="tag">Connect.<i>•</i>Guide.<i>•</i>Advocate.</div>
<div class="main">{inner}</div>
<div class="foot"><img src="head.jpg"><div><div class="n">Lenny Zbinden | Senior Real Estate Advisor | Redfin</div><div class="l">REALTOR® <span style="color:#bbb;margin:0 8px">|</span> NV Lic. S.0042232 <span style="color:#bbb;margin:0 8px">|</span> <b style="color:#A02021;letter-spacing:2px;font-size:16px">CONNECT. GUIDE. ADVOCATE.</b></div><div class="c">(702) 526-2713 | lennyzbindenrealtor.com</div></div>{cnt}</div>
</body></html>"""
def head(k,h): return f'<div class="kick">{k}</div><h1>{h}</h1><div class="bar"></div>'
def one(k,h,big,bl,sub,tk):
    return head(k,h)+f'<div class="panel one"><div class="big">{big}</div><div class="bl">{bl}</div><div class="sub">{sub}</div><div class="tk">{tk}</div></div><div class="src">Source: {SRC}</div>'
def two(k,h,a,b,tk):
    st=''.join(f'<div class="st"><div class="v vx">{v}</div><div class="lb lx">{l}</div></div>' for v,l in (a,b))
    return head(k,h)+f'<div class="panel one"><div class="grid c2x" style="--cols:2">{st}</div><div class="tk">{tk}</div></div><div class="src">Source: {SRC}</div>'
S={}
S[1]=('<div class="kick">Las Vegas Home Buyers</div><h1 class="cov" style="margin-top:10px">Shopping for a Las Vegas<br>Home This Winter?</h1>'
      '<div class="edge">Here\'s Your <span>Edge.</span></div><div class="bar" style="margin:20px 0 0"></div>'
      '<div class="lede">What October\'s numbers show, plus my tip<br>for buyers who want to be ready.</div><div class="save">Save this</div>')
S[2]=one("Median Sale Price","What Homes Are Selling For","$475,000","Median single-family sale price","+0.1% vs. October 2025","Below the $490,000 high set in May &amp; June")
S[3]=one("More Choices","More Homes on the Market","8,112","Single-family homes listed without offers","+7.6% vs. a year ago","That can mean more room to negotiate.")
S[4]=two("Supply","Nearly a Six-Month Supply",("Nearly 6","Months of supply, October 2026"),("Just over 4.5","Months of supply, a year earlier"),"More choices if you're prepared.")
S[5]=two("Pace","Well-Priced Homes Keep Moving",("72.4%","Sold within 60 days"),("26.2%","Cash sales"),"A solid pre-approval matters when you're competing.")
S[6]=(head("Lenny's Tip","Be Ready Before You Tour")+'<div class="panel one"><div class="tips">'
      '<div class="tip"><b>1</b><span>Get your financing verified before you tour</span></div>'
      '<div class="tip"><b>2</b><span>Know your top 3 must-haves</span></div>'
      '<div class="tip"><b>3</b><span>Ask about seller credits toward closing costs or a rate buydown</span></div>'
      '</div></div><div class="ask">It never hurts to ask.</div><div class="cta">Schedule a consultation</div>')
def shot(name, htmltext, w=1080, h=1080):
    p=f"{D}/{name}.html"; open(p,"w").write(htmltext)
    subprocess.run(['timeout','60','google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars',f'--window-size={w},{h}','--virtual-time-budget=3000',f'--screenshot={OUT}/{name}.png',f'file://{p}'],capture_output=True)
for n,inner in S.items(): shot(f"mon-winter-edge-slide-{n}", page(n,inner))
# story base: slide 2 without the counter (composited to 1080x1920 in build_story.py)
open(f"{D}/story-base.html","w").write(page(2,S[2],counter=False))
subprocess.run(['timeout','60','google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--window-size=1080,1080','--virtual-time-budget=3000',f'--screenshot={D}/story-base.png',f'file://{D}/story-base.html'],capture_output=True)
