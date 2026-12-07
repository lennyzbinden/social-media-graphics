# Wed 12/9 Ashley P. review: same pipeline as Abraham M. (template-review-desk-old.html + hero-office-cga.jpg,
# headless Chrome 1080x1080) then Story = blurred letterbox (build_wed_sat.py), Reel = slow push-in on Story (ffmpeg)
import subprocess, urllib.parse as u, os
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(D)
q="Lenny and Kelli made the process of buying our first home so easy! They helped guide us the whole way and answered all 2 million of our questions!"
qs=u.urlencode({'quote':q,'name':'Ashley P.','role':'First-Time Home Buyer'},quote_via=u.quote)
feedp=f"{OUT}/wed-review-ashley-p.png"
subprocess.run(['timeout','60','google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--window-size=1080,1080','--virtual-time-budget=3000',f'--screenshot={feedp}',f'file://{D}/template-review-desk-ashley.html?{qs}'],capture_output=True)
feed=Image.open(feedp).convert("RGB"); assert feed.size==(1080,1080)
def story(feed, out, title=None):
    W,H=1080,1920
    bg=feed.resize((H,H),Image.LANCZOS); l=(bg.width-W)//2; bg=bg.crop((l,0,l+W,H)).filter(ImageFilter.GaussianBlur(48))
    bg=ImageEnhance.Color(ImageEnhance.Brightness(bg).enhance(0.72)).enhance(0.85)
    bg.paste(feed,(0,420))
    if title:
        d=ImageDraw.Draw(bg); P="/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-"
        y=170
        for t,fo in title:
            f=ImageFont.truetype(P+fo[0]+".ttf",fo[1]); w=d.textlength(t,font=f)
            d.text(((W-w)/2,y),t,font=f,fill=fo[2]); y+=int(fo[1]*1.25)
    bg.save(out,optimize=True)
story(feed,f"{OUT}/wed-review-ashley-p-story.png")
s2=Image.open(f"{D}/story-base.png").convert("RGB"); assert s2.size==(1080,1080)
story(s2,f"{OUT}/mon-winter-edge-story.png",[("Shopping for a Las Vegas",("Bold",58,(255,255,255))),("Home This Winter?",("Bold",58,(255,255,255)))])
