import sys, os, json, html, random, re
from PIL import ImageFont
P = sys.argv[1]
os.makedirs(f"{P}/compositions", exist_ok=True)
MONT = f"{P}/assets/fonts/Montserrat.ttf"
DUR = 98.0
GOLD, CREAM, INK = "#F5B700", "#F7F0E3", "#2A2216"
esc = html.escape

def fit(text, maxw, cap, wght=900, ls=-0.02):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([wght])
    w = f.getlength(text) + ls * 100 * (len(text) - 1)
    return int(min(cap, maxw / w * 100))
def textw(text, fs, wght=900, ls=-0.02):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([wght])
    return (f.getlength(text) + ls * 100 * (len(text) - 1)) * fs / 100

# palavras com tempo real (alinhamento CTC) levadas para o tempo do vídeo cortado
F = json.load(open(sys.argv[2])); _w = json.load(open(sys.argv[3]))
def mp(t):
    o = 0
    for a, b in F:
        if t < a / 30: return o / 30
        if t <= b / 30: return (o + t * 30 - a) / 30
        o += b - a
    return o / 30
WORDS = [{"w": w, "s": round(mp(s), 3), "e": round(mp(e), 3)} for w, s, e in _w]

# ================= SISTEMA VISUAL (versão refinada) =================
GOLD, CREAM, INK = "#E9B949", "#F4EDE0", "#1A140C"
GRAD = "linear-gradient(180deg,#F8E3A6 0%,#E9B949 55%,#C98F24 100%)"
CAP_Y = 1285

BASE_CSS = f"""
@font-face{{font-family:'MontserratV';src:url('assets/fonts/Montserrat.ttf');font-weight:100 900;}}
@font-face{{font-family:'PlayfairV';src:url('assets/fonts/PlayfairDisplay-Italic.ttf');font-weight:400 900;font-style:italic;}}
#root{{position:absolute;inset:0;font-family:'Inter',sans-serif;color:{CREAM};}}
.c{{position:absolute;left:0;right:0;text-align:center;}}
.lab{{font:600 32px 'Inter';letter-spacing:.24em;color:{CREAM};white-space:nowrap;text-shadow:0 0 5px rgba(0,0,0,.95),0 0 12px rgba(0,0,0,.9),0 0 26px rgba(0,0,0,.85);}}
.H{{font-family:'MontserratV';font-weight:800;letter-spacing:-.015em;line-height:1;white-space:nowrap;}}
.it{{font-family:'PlayfairV';font-style:italic;font-weight:500;white-space:nowrap;}}
.w{{display:inline-block;}}
.m{{display:inline-block;overflow:hidden;vertical-align:top;padding:0 .04em .08em;margin:0 -.04em -.08em;}}
.acc{{background:{GRAD};-webkit-background-clip:text;background-clip:text;color:transparent;}}
.pill{{display:inline-flex;align-items:center;gap:14px;padding:14px 30px;border-radius:999px;border:1.5px solid rgba(233,185,73,.75);background:rgba(14,11,7,.55);color:{CREAM};font:600 30px 'Inter';letter-spacing:.2em;white-space:nowrap;}}
.dot{{width:12px;height:12px;border-radius:50%;background:{GOLD};box-shadow:0 0 14px {GOLD};}}
.panel{{position:absolute;background:linear-gradient(160deg,rgba(26,21,14,.93),rgba(10,8,5,.90));border:1.5px solid rgba(233,185,73,.42);border-radius:26px;box-shadow:0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,240,200,.08);}}
.hair{{height:1.5px;background:linear-gradient(90deg,{GOLD},rgba(233,185,73,0));transform-origin:0 50%;}}
.ab{{position:absolute;left:0;top:0;}}
"""
def scene(cid, body, js, css=""):
    js = re.sub(r"""tl\.set\((["'][^"']+["']),\{([^{}]*)\},0\);""", r"gsap.set(\1,{\2});", js)
    open(f"{P}/compositions/{cid}.html", "w").write(f"""<template>
  <style>{BASE_CSS}{css}</style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-layout-allow-overflow>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
""")
def W(text, cls, mask=False, acc=False):
    out = []
    for i, w in enumerate(text.split()):
        a = acc or w.startswith("*"); w = w.strip("*")
        s = f'<span class="w {cls} {cls}-{i}"><span class="{"acc" if a else ""}">{esc(w)}</span></span>'
        out.append(f'<span class="m">{s}</span>' if mask else s)
    return " ".join(out)
def fade(sel, t, d=.6, y=12, st=0): return f'    tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out",stagger:{st}}},{t:.3f});\n'
def rise(sel, t, d=.8, st=.06): return f'    tl.fromTo("{sel}",{{yPercent:135}},{{yPercent:0,duration:{d},ease:"expo.out",stagger:{st}}},{t:.3f});\n'
def soft(sel, t, d=.7): return f'    tl.fromTo("{sel}",{{opacity:0,scale:.97,filter:"blur(6px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{t:.3f});\n'
def hair(sel, t, d=.8): return f'    tl.fromTo("{sel}",{{scaleX:0}},{{scaleX:1,duration:{d},ease:"power3.inOut"}},{t:.3f});\n'
def out_(sel, t, d=.35): return f'    tl.to("{sel}",{{opacity:0,y:-10,duration:{d},ease:"power2.in"}},{t:.3f});\n'
def lab_words(cls, n, times): return "".join(fade(f".{cls}-{i}", t, .5, 8) for i, t in zip(range(n), times))
def check_svg(i, size=34):
    return f'''<svg width="{size}" height="{size}" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10.6" fill="none" stroke="{GOLD}" stroke-width="1.4" opacity=".55"/><path class="ckp" id="ckp{i}" d="M7 12.4l3.3 3.3L17.2 8.6" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="16" stroke-dashoffset="16"/></svg>'''
def draw(sel, t, d=.45): return f'    tl.fromTo("{sel}",{{strokeDashoffset:16}},{{strokeDashoffset:0,duration:{d},ease:"power2.out"}},{t:.3f});\n'

S = []; CAP_OFF = [(0,2.66),(9.80,13.75),(22.6,26.4),(41.6,44.15),(71.1,74.2),(86.75,99)]
def add(cid, a, b): S.append((cid, a, round(b,3))); return a, b - a
def panel_in(sel,t=.05): return f'    tl.fromTo("{sel}",{{opacity:0,y:30,scale:.98}},{{opacity:1,y:0,scale:1,duration:.8,ease:"expo.out"}},{t:.3f});\n'
def panel_out(sel,d): return f'    tl.to("{sel}",{{opacity:0,y:-24,duration:.32,ease:"power2.in"}},{d-.34:.3f});\n'
def ico(p, s=64, w=1.5, extra=""): return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{GOLD}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}{extra}</svg>'
BUILD='<path d="M3 9.5 12 4l9 5.5z"/><path d="M5.5 10v7M10 10v7M14 10v7M18.500 10v7M3.500 17.500h17M2.500 20.300h19"/>'
TABLE='<circle cx="6" cy="7" r="2"/><circle cx="12" cy="5.500" r="2"/><circle cx="18" cy="7" r="2"/><path d="M3 13h18M5.500 13v6M18.500 13v6"/>'
def base_c(size,bottom): return bottom-int(size*.86)

# 1 GANCHO
a,d=add("hook",0,2.67)
fs=fit("CONGELADO",930,300,800)
flakes="".join(f'<div class="fl ab" style="left:{(i*197+60)%1040}px;top:{(i*331)%1500}px;width:{4+i%4*2}px;height:{4+i%4*2}px;border-radius:50%;background:rgba(225,240,255,.75)"></div>' for i in range(26))
scene("hook",f"""    <div class="ab" id="ice" style="width:1080px;height:1920px;box-shadow:inset 0 0 220px 60px rgba(190,220,245,.34)"></div>{flakes}
    <div class="c lab" style="top:{base_c(fs,596)-58}px;font-size:34px">{W("O SEU PRECATÓRIO PODE SER","h1")}</div>
    <div class="c H" style="top:{base_c(fs,596)}px;font-size:{fs}px;filter:drop-shadow(0 12px 30px rgba(0,0,0,.55))">{W("CONGELADO","hb",True,True)}</div>
    <div class="c it" id="hz" style="top:{CAP_Y-14}px;font-size:92px;font-weight:700;color:{CREAM};text-shadow:0 6px 28px rgba(0,0,0,.8)">sem prazo</div>""",
f"""    tl.set("#ice,.fl,#hz",{{opacity:0}},0);
    tl.fromTo(".h1",{{opacity:.001,y:8}},{{opacity:1,y:0,duration:.3,ease:"power3.out",stagger:.07}},0.02);
{rise('.hb',.55,.8)}    tl.to("#ice",{{opacity:1,duration:.5}},1.25);
    tl.to(".fl",{{opacity:.8,duration:.4,stagger:.015}},1.25);
    tl.fromTo(".fl",{{y:0}},{{y:120,duration:1.45,ease:"none"}},1.2);
{soft('#hz',1.8,.45)}    tl.to("#ice,.fl",{{opacity:0,duration:.2}},{d-.22:.3f});
    tl.to(".hb",{{yPercent:105,duration:.3,ease:"power3.in"}},{d-.32:.3f});
    tl.to(".h1,#hz",{{opacity:0,duration:.22}},{d-.24:.3f});""")

# 2 A MESA
a,d=add("mesa",2.67,5.93); L=lambda t:t-a
def node(i,x,icon,lab): return f'''<div class="nd" id="nd{i}" style="position:absolute;left:{x}px;top:48px;width:300px;text-align:center"><div style="width:132px;height:132px;margin:0 auto 22px;border-radius:50%;border:1.5px solid rgba(233,185,73,.6);display:flex;align-items:center;justify-content:center;background:rgba(233,185,73,.06)">{icon}</div><div class="lab" style="font-size:30px;letter-spacing:.14em">{lab}</div></div>'''
scene("mesa",f"""    <div class="panel" id="ms" style="left:70px;top:280px;width:940px;height:330px">
      {node(0,60,ico(BUILD,72),"QUEM DEVE")}{node(1,580,ico(TABLE,72),"QUEM DECIDE")}
      <div class="ab" id="ml" style="left:300px;top:112px;width:340px;height:3px;background:{GOLD};transform-origin:0 50%"></div>
      <div class="c it" id="mt" style="top:246px;font-size:46px;color:{CREAM}">mesma mesa</div>
    </div>""",
panel_in('#ms')+f'    tl.set(".nd,#mt",{{opacity:0}},0);\n'+fade('#nd0',.12,.5)+fade('#nd1',L(3.68),.5)+hair('#ml',L(4.24),.7)+soft('#mt',L(4.42),.6)+panel_out('#ms',d))

# 3 O QUE É
a,d=add("prec",7.27,13.80); L=lambda t:t-a
def row(cls,i,y,lab,h=72,last=False): return f'''<div class="{cls} ab" id="{cls}{i}" style="left:46px;top:{y}px;width:848px;height:{h}px;display:flex;align-items:center;gap:22px;border-bottom:{'none' if last else '1px solid rgba(244,237,224,.12)'}">{check_svg(20+i,40)}<span style="font:500 37px 'Inter';color:{CREAM};white-space:nowrap">{lab}</span></div>'''
scene("prec",f"""    <div class="panel" id="pr" style="left:70px;top:238px;width:940px;height:360px">
      <div class="lab" style="position:absolute;left:46px;top:38px;color:{GOLD}">PRECATÓRIO</div>
      <div class="it" id="pd" style="position:absolute;left:46px;top:92px;font-size:55px;color:{CREAM}">o dinheiro que o governo te deve</div>
      <div class="hair ab" id="ph" style="left:46px;top:188px;width:848px"></div>
      {row('pi',0,196,'Vitória na Justiça')}{row('pi',1,268,'Processo sem caber mais recurso',72,True)}
    </div>""",
panel_in('#pr')+'    tl.set(".pi,#pd",{opacity:0},0);\n'+soft('#pd',L(8.31),.7)+hair('#ph',L(9.3))+fade('#pi0',L(10.4),.5)+draw('#ckp20',L(11.1))+fade('#pi1',L(11.65),.5)+draw('#ckp21',L(13.3))+panel_out('#pr',d))

# 4 FILA
a,d=add("fila",13.80,17.93); L=lambda t:t-a
PER='<circle cx="12" cy="7.500" r="3.600"/><path d="M4.800 20c.6-4.400 3.300-6.600 7.200-6.600s6.600 2.200 7.200 6.600"/>'
def per(i,g): return f'<div class="pp" style="width:84px;text-align:center"><svg width="{76 if g else 62}" height="{76 if g else 62}" viewBox="0 0 24 24" fill="{GOLD if g else "none"}" stroke="{GOLD if g else "rgba(244,237,224,.55)"}" stroke-width="1.500">{PER}</svg></div>'
scene("fila",f"""    <div class="panel" id="fp" style="left:70px;top:244px;width:940px;height:350px;overflow:hidden">
      <div style="position:absolute;left:46px;top:32px;display:flex;align-items:center;gap:18px" id="fo">{check_svg(30,40)}<span style="font:500 37px 'Inter';color:{CREAM}">Valor no orçamento</span></div>
      <div class="hair ab" id="fh" style="left:46px;top:98px;width:848px"></div>
      <div class="lab ab" id="fl" style="left:46px;top:128px;font-size:30px;color:{GOLD}">FILA DE PAGAMENTO</div>
      <div class="ab" id="fr" style="left:40px;top:192px;width:860px;display:flex;align-items:flex-end;justify-content:space-between">{''.join(per(i,i==8) for i in range(9))}</div>
      <div class="lab ab" id="fv" style="left:797px;top:290px;font-size:28px;letter-spacing:.08em;color:{GOLD}">VOCÊ</div>
    </div>""",
panel_in('#fp')+'    tl.set("#fo,#fl,.pp,#fv",{opacity:0},0);\n'+fade('#fo',L(14.04),.5)+draw('#ckp30',L(14.7))+hair('#fh',L(15.2))+fade('#fl',L(15.55),.5)+fade('.pp',L(15.76),.4,14,.06)+soft('#fv',L(16.4),.5)+panel_out('#fp',d))

# 5 GERAÇÕES (P&B)
a,d=add("ger",17.93,22.60); L=lambda t:t-a
def gn(i,x,t,s): return f'<div class="gn ab" id="gn{i}" style="left:{x-150}px;top:{430-s//2}px;width:300px;text-align:center"><svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.300">{PER}</svg><div class="it" style="font-size:52px;font-weight:600;color:#fff;margin-top:14px;text-shadow:0 4px 18px rgba(0,0,0,.8)">{t}</div></div>'
scene("ger",f"""    <div id="bT" class="ab" style="width:1080px;height:120px;background:#000"></div><div id="bB" class="ab" style="top:1800px;width:1080px;height:120px;background:#000"></div>
    <div class="ab gl" id="gl0" style="left:270px;top:429px;width:180px;height:2px;background:rgba(255,255,255,.7);transform-origin:0 50%"></div><div class="ab gl" id="gl1" style="left:630px;top:429px;width:180px;height:2px;background:rgba(255,255,255,.7);transform-origin:0 50%"></div>
    {gn(0,180,'você',130)}{gn(1,540,'filhos',130)}{gn(2,900,'netos',130)}
    <div class="ab" id="coin" style="left:158px;top:330px;width:44px;height:44px;border-radius:50%;background:{GRAD};box-shadow:0 0 26px rgba(233,185,73,.7);font:800 24px 'Inter';color:{INK};display:flex;align-items:center;justify-content:center;opacity:0" data-layout-ignore>R$</div>""",
f"""    tl.set(".gn",{{opacity:0}},0);
    tl.fromTo("#bT",{{y:-120}},{{y:0,duration:.7,ease:"expo.out"}},0);
    tl.fromTo("#bB",{{y:120}},{{y:0,duration:.7,ease:"expo.out"}},0);
{fade('#gn0',.15,.6)}    tl.to("#coin",{{opacity:1,duration:.4}},{L(19.33):.3f});
{hair('#gl0',L(19.77),.6)}{fade('#gn1',L(20.15),.5)}    tl.to("#coin",{{x:360,duration:.8,ease:"power2.inOut"}},{L(19.77):.3f});
{hair('#gl1',L(21.15),.7)}{fade('#gn2',L(21.75),.45)}    tl.to("#coin",{{x:720,duration:.8,ease:"power2.inOut"}},{L(21.2):.3f});
    tl.to(".gn,.gl,#coin",{{opacity:0,duration:.22}},{d-.24:.3f});
    tl.to("#bT",{{y:-120,duration:.3,ease:"power3.in"}},{d-.3:.3f});
    tl.to("#bB",{{y:120,duration:.3,ease:"power3.in"}},{d-.3:.3f});""")

# 6 EC 143 (atrás)
a,d=add("ec",22.60,26.43); L=lambda t:t-a
f7=fit("143",700,275,800); r=""
for i,g in enumerate("143"):
    q="".join(f'<div class="acc" {"data-layout-ignore" if j<10 else ""} style="height:{f7}px">{k}</div>' for j,k in enumerate(list(range(10))+[int(g)]))
    r+=f'<span class="m" style="height:{f7}px;line-height:1;padding:0;margin:0"><span class="w r{i}" style="display:block">{q}</span></span>'
scene("ec",f"""    <div class="c" style="top:246px"><span class="pill" id="ag"><span class="dot"></span>AGORA</span></div>
    <div class="c lab" style="top:338px">{W("EMENDA CONSTITUCIONAL Nº","e1")}</div>
    <div class="c H" style="top:{base_c(f7,598)}px;font-size:{f7}px;filter:drop-shadow(0 12px 34px rgba(0,0,0,.55))">{r}</div>""",
'    tl.set(".e1,#ag,.r0,.r1,.r2",{opacity:0},0);\n'+soft('#ag',.05,.5)+lab_words('e1',3,[L(23.47),L(23.89),L(24.2)])+
"".join(f'    tl.fromTo(".r{i}",{{y:0}},{{y:-{f7*10},duration:{.9+i*.18:.2f},ease:"expo.out"}},{L(24.25):.3f});\n' for i in range(3))+
f"""    tl.fromTo(".r0,.r1,.r2",{{opacity:0}},{{opacity:1,duration:.25}},{L(24.25):.3f});
    tl.to(".r0,.r1,.r2",{{yPercent:25,opacity:0,duration:.35,ease:"power3.in"}},{d-.38:.3f});
{out_('.e1,#ag',d-.33,.3)}""")

# 7 INCIDENTE
a,d=add("inc",26.43,33.07); L=lambda t:t-a
scene("inc",f"""    <div class="panel" id="ic" style="left:70px;top:275px;width:940px;height:340px;overflow:hidden">
      <div class="lab ab" id="i0" style="left:46px;top:40px;font-size:30px;color:rgba(244,237,224,.7)">MESMO DEPOIS DE TUDO ISSO</div>
      <div class="ab" id="i1" style="left:46px;top:92px;font:500 40px 'Inter';color:{CREAM};white-space:nowrap">O governo pode pedir uma revisão</div>
      <div class="hair ab" id="i2" style="left:46px;top:164px;width:848px"></div>
      <div class="H ab" style="left:46px;top:186px;font-size:58px">{W("*Incidente* *de*","i3",True)}</div>
      <div class="H ab" style="left:46px;top:248px;font-size:58px">{W("*conformidade*","i4",True)}</div>
      <div class="ab" id="i5" style="left:700px;top:178px">{ico('<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 15.500h4"/>',128,1)}</div>
      <div class="ab" id="i6" style="left:690px;top:180px;width:150px;height:3px;background:{GOLD};box-shadow:0 0 18px {GOLD}"></div>
    </div>""",
panel_in('#ic')+'    tl.set("#i0,#i1,#i5,#i6",{opacity:0},0);\n'+fade('#i0',.12,.5)+fade('#i1',L(27.8),.6)+hair('#i2',L(29.5))+fade('#i5',L(29.6),.6)+rise('.i3',L(30.75),.7)+rise('.i4',L(31.95),.7)+
f"""    tl.to("#i6",{{opacity:1,duration:.2}},{L(29.9):.3f});
    tl.fromTo("#i6",{{y:0}},{{y:122,duration:.8,ease:"sine.inOut",repeat:2,yoyo:true}},{L(29.9):.3f});
    tl.to("#i6",{{opacity:0,duration:.2}},{L(32.2):.3f});
"""+panel_out('#ic',d))

# 8 SUSPENSO
a,d=add("susp",33.07,36.63); L=lambda t:t-a
scene("susp",f"""    <div class="panel" id="su" style="left:70px;top:262px;width:940px;height:300px">
      <div class="lab ab" style="left:46px;top:42px;font-size:32px">PAGAMENTO</div>
      <div class="lab ab" id="s1" style="left:auto;right:46px;top:42px;font-size:32px;color:{GOLD}">SUSPENSO</div>
      <div class="ab" style="left:46px;top:116px;width:848px;height:14px;border-radius:7px;background:rgba(244,237,224,.13)"><div id="sb" style="width:58%;height:14px;border-radius:7px;background:{GRAD};transform-origin:0 50%"></div></div>
      <div class="ab" id="sp" style="left:502px;top:87px;width:72px;height:72px;border-radius:50%;background:#15100A;border:2px solid {GOLD};display:flex;align-items:center;justify-content:center;gap:9px"><i style="width:8px;height:28px;border-radius:3px;background:{GOLD}"></i><i style="width:8px;height:28px;border-radius:3px;background:{GOLD}"></i></div>
      <div class="ab it" id="s2" style="left:46px;top:196px;font-size:50px;color:{CREAM}">enquanto a revisão não termina</div>
    </div>""",
panel_in('#su')+'    tl.set("#s1,#sp,#s2",{opacity:0},0);\n'+f'    tl.fromTo("#sb",{{scaleX:0}},{{scaleX:1,duration:2.4,ease:"power1.out"}},.25);\n'+soft('#s2',L(33.6),.7)+soft('#sp',L(35.8),.35)+soft('#s1',L(35.95),.4)+
f'    tl.to("#sb",{{filter:"saturate(.15) brightness(.8)",duration:.4}},{L(35.95):.3f});\n'+panel_out('#su',d))

# 9 PRAZO EM BRANCO
a,d=add("prazo",36.63,41.60); L=lambda t:t-a
scene("prazo",f"""    <div class="panel" id="pz" style="left:70px;top:260px;width:940px;height:330px">
      <div class="lab ab" style="left:46px;top:40px;color:{GOLD}">PRAZO DA SUSPENSÃO</div>
      <div class="hair ab" id="z0" style="left:46px;top:100px;width:848px"></div>
      <div class="ab" style="left:46px;top:130px;display:flex;gap:18px">{''.join(f'<div class="bx" style="width:92px;height:112px;border-radius:14px;border:1.500px dashed rgba(233,185,73,.55)"></div>' for _ in range(3))}</div>
      <div class="ab" id="cu" style="left:90px;top:156px;width:4px;height:60px;background:{GOLD}"></div>
      <div class="ab it" id="z1" style="left:410px;top:150px;font-size:62px;color:{CREAM}">a emenda não diz</div>
      <div class="lab ab" id="z2" style="left:46px;top:270px;font-size:28px;letter-spacing:.12em;color:rgba(244,237,224,.7)">QUANTO TEMPO PODE DURAR</div>
    </div>""",
panel_in('#pz')+'    tl.set(".bx,#z1,#z2,#cu",{opacity:0},0);\n'+hair('#z0',.3)+fade('.bx',.5,.5,12,.1)+f'    tl.fromTo("#cu",{{opacity:0}},{{opacity:1,duration:.05,repeat:9,yoyo:true,repeatDelay:.38}},.9);\n'+soft('#z1',L(38.2),.6)+fade('#z2',L(38.8),.6)+panel_out('#pz',d))

# 10 UM ANO, DOIS ANOS (atrás)
a,d=add("anos",41.60,44.20); L=lambda t:t-a
fa=fit("2 ANOS?",900,260,800); fb=fit("NINGUÉM SABE",950,240,800)
scene("anos",f"""    <div class="c H" style="top:{base_c(fa,568)}px;font-size:{fa}px">{W("1 ANO?","y1",True,True)}</div>
    <div class="c H" style="top:{base_c(fa,568)}px;font-size:{fa}px">{W("2 ANOS?","y2",True,True)}</div>
    <div class="c H" style="top:{base_c(fb,566)}px;font-size:{fb}px">{W("NINGUÉM SABE","y3",True)}</div>""",
rise('.y1',L(41.68),.5)+f'    tl.to(".y1",{{yPercent:-105,duration:.22,ease:"power2.in"}},{L(42.24):.3f});\n'+rise('.y2',L(42.44),.5)+f'    tl.to(".y2",{{yPercent:-105,duration:.22,ease:"power2.in"}},{L(43.08):.3f});\n'+rise('.y3',L(43.28),.5)+f'    tl.to(".y3",{{opacity:0,duration:.2}},{d-.21:.3f});')

# 11 TRÊS DATAS
a,d=add("datas",44.20,63.73); L=lambda t:t-a
D3=[("Até 31/12","O pedido impede a entrada","na fila",46.6,49.31),("31/12 a 1º/2","Suspende quem já estava","na fila",51.8,54.91),("Publicação","União já pode travar","precatórios antigos",57.66,58.36)]
rr="".join(f'''<div class="dr ab" id="dr{i}" style="left:0;top:{90+i*91}px;width:940px;height:91px">
  <div class="ab db" id="db{i}" style="left:0;top:8px;width:5px;height:74px;border-radius:3px;background:{GOLD};transform-origin:50% 0"></div>
  <div class="ab H acc" style="left:46px;top:21px;font-size:42px;padding-bottom:6px">{x}</div>
  <div class="ab dt" id="dt{i}" style="left:392px;top:6px;font:500 34px/39px 'Inter';color:{CREAM};white-space:nowrap">{y}<br>{z}</div></div>''' for i,(x,y,z,_,_) in enumerate(D3))
js=panel_in('#dp')+'    tl.set(".dr,.dt,.db",{opacity:0},0);\n'+rise('.d0',L(44.3),.7)+hair('#dh',.5)
for i,(_,_,_,s,e) in enumerate(D3):
    js+=fade(f'#dr{i}',L(s),.5)+f'    tl.set("#db{i}",{{opacity:1}},{L(s):.3f});\n    tl.fromTo("#db{i}",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"power3.out",immediateRender:false}},{L(s):.3f});\n'+fade(f'#dt{i}',L(e),.55,10)
    if i<2: js+=f'    tl.to("#dr{i}",{{opacity:.42,duration:.5}},{L(D3[i+1][3])-.05:.3f});\n'
js+=f'    tl.to("#dr0,#dr1",{{opacity:1,duration:.5}},{L(61.9):.3f});\n'+panel_out('#dp',d)
scene("datas",f"""    <div class="panel" id="dp" style="left:70px;top:215px;width:940px;height:368px;overflow:hidden">
      <div class="lab ab" style="left:46px;top:30px;color:{GOLD}">{W("GUARDE ESTAS 3 DATAS","d0",True)}</div>
      <div class="hair ab" id="dh" style="left:46px;top:84px;width:848px"></div>{rr}
    </div>""",js)

# 12 OAB > STF
a,d=add("stf",63.73,71.13); L=lambda t:t-a
def st(i,x,w,t): return f'<div class="sn ab" id="sn{i}" style="left:{x}px;top:112px;width:{w}px;height:104px;border-radius:18px;border:1.500px solid rgba(233,185,73,.6);background:rgba(233,185,73,.07);display:flex;align-items:center;justify-content:center"><span class="H" style="font-size:{44 if i<2 else 36}px;line-height:1.050;text-align:center;color:{CREAM if i<2 else GOLD}">{t}</span></div>'
scene("stf",f"""    <div class="panel" id="sf" style="left:70px;top:244px;width:940px;height:330px">
      <div class="lab ab" style="left:46px;top:40px;font-size:30px;color:{GOLD}">AÇÃO CONTRA A EMENDA</div>
      {st(0,46,190,'OAB')}{st(1,316,190,'STF')}{st(2,586,308,'Julgamento<br>final')}
      <div class="ab" id="a0" style="left:246px;top:163px;width:60px;height:2px;background:{GOLD};transform-origin:0 50%"></div><div class="ab" id="a1" style="left:516px;top:163px;width:60px;height:2px;background:{GOLD};transform-origin:0 50%"></div>
      <div class="ab it" id="sx" style="left:46px;top:240px;font-size:48px;color:{CREAM}">sem decisão rápida</div>
    </div>""",
panel_in('#sf')+'    tl.set(".sn,#sx",{opacity:0},0);\n'+fade('#sn0',L(63.9),.5)+hair('#a0',L(65.0),.4)+fade('#sn1',L(65.4),.5)+hair('#a1',L(67.7),.6)+fade('#sn2',L(68.6),.5)+soft('#sx',L(69.83),.6)+panel_out('#sf',d))

# 13 VALENDO HOJE (atrás)
a,d=add("vale",71.13,74.23); L=lambda t:t-a
fv=fit("VALENDO",930,280,800)
scene("vale",f"""    <div class="c lab" style="top:{base_c(fv,592)-54}px;font-size:34px">{W("A REGRA JÁ ESTÁ","v1")}</div>
    <div class="c H" style="top:{base_c(fv,592)}px;font-size:{fv}px;filter:drop-shadow(0 12px 30px rgba(0,0,0,.5))">{W("VALENDO","v2",True,True)}</div>
    <div class="c it" id="vh" style="top:{CAP_Y-14}px;font-size:96px;font-weight:700;color:{CREAM};text-shadow:0 6px 28px rgba(0,0,0,.8)">hoje</div>""",
'    tl.set(".v1,#vh",{opacity:0},0);\n'+lab_words('v1',4,[L(71.85),L(71.97),L(72.27),L(72.49)])+rise('.v2',L(72.6),.8)+soft('#vh',L(73.4),.4)+f'    tl.to(".v2",{{yPercent:105,duration:.3,ease:"power3.in"}},{d-.31:.3f});\n    tl.to(".v1,#vh",{{opacity:0,duration:.2}},{d-.21:.3f});')

# 14 SALVE / ENVIE
a,d=add("salva",74.23,80.50); L=lambda t:t-a
BM='M6 3.500h12v17l-6-4.500-6 4.500z'; PL='M21 3 10.500 13.500M21 3l-6.500 18-4-7.500L3 9.500z'
def act(i,x,p,t,s): return f'''<div class="ac ab" id="ac{i}" style="left:{x}px;top:44px;width:400px;text-align:center"><svg width="104" height="104" viewBox="0 0 24 24" stroke="{GOLD}" stroke-width="1.300" stroke-linejoin="round" stroke-linecap="round"><path d="{p}" fill="none"/><path id="af{i}" d="{p}" fill="{GOLD}" stroke="none"/></svg><div class="H" style="font-size:46px;margin-top:20px;color:{CREAM}">{t}</div><div style="font:500 31px/38px 'Inter';margin-top:12px;color:rgba(244,237,224,.8)">{s}</div></div>'''
scene("salva",f"""    <div class="panel" id="sa" style="left:70px;top:240px;width:940px;height:350px">
      {act(0,40,BM,'Salve','para rever<br>as datas')}{act(1,500,PL,'Envie','para quem espera<br>um precatório')}
      <div class="ab" id="sv" style="left:469px;top:60px;width:1.500px;height:230px;background:linear-gradient(180deg,transparent,rgba(233,185,73,.6),transparent)"></div>
    </div>""",
panel_in('#sa')+'    tl.set(".ac,#af0,#af1,#sv",{opacity:0},0);\n'+fade('#ac0',.12,.5)+f'    tl.to("#af0",{{opacity:1,duration:.3}},{L(74.9):.3f});\n    tl.to("#sv",{{opacity:1,duration:.5}},{L(76.9):.3f});\n'+fade('#ac1',L(77.1),.5)+f'    tl.to("#af1",{{opacity:1,duration:.3}},{L(77.8):.3f});\n'+panel_out('#sa',d))

# 15 QUANTO VALERIA
a,d=add("quanto",80.50,86.75); L=lambda t:t-a
fq=fit("ANTES, AGORA",900,140,800)
scene("quanto",f"""    <div class="c lab" style="top:300px">{W("QUANTO VALERIA RECEBER","q1")}</div>
    <div class="c H" style="top:362px;font-size:{fq}px;filter:drop-shadow(0 10px 28px rgba(0,0,0,.5))">{W("*ANTES,* *AGORA*","q2",True)}</div>
    <div class="c" style="top:{362+fq+34}px"><span class="pill" id="q3" style="letter-spacing:.06em;font-size:34px">{check_svg(40,38)}Desconto claro na proposta</span></div>""",
'    tl.set(".q1,#q3",{opacity:0},0);\n'+lab_words('q1',3,[L(82.0),L(82.4),L(82.85)])+f'    tl.fromTo(".q2-0",{{yPercent:135}},{{yPercent:0,duration:.7,ease:"expo.out"}},{L(83.45):.3f});\n    tl.fromTo(".q2-1",{{yPercent:135}},{{yPercent:0,duration:.7,ease:"expo.out"}},{L(84.0):.3f});\n'+soft('#q3',L(84.95),.5)+draw('#ckp40',L(85.6))+out_('.q1,.q2,#q3',d-.33,.3))

# 16 DIRECT
a,d=add("direct",86.75,88.85); L=lambda t:t-a
scene("direct",f"""    <div class="c lab" style="top:330px">{W("ME CHAMA NO","z1")}</div>
    <div class="c H" style="top:392px;font-size:{fit('DIRECT',760,210,800)}px">{W("*DIRECT*","z2",True)}</div>""",
'    tl.set(".z1",{opacity:0},0);\n'+lab_words('z1',3,[.04,.12,.2])+rise('.z2',.3,.6)+out_('.z1,.z2',1.25,.6))
# ================= FECHAMENTO: LOGO ASSINADA =================
a, d = add("final", 87.85, DUR)
LG = json.load(open(sys.argv[4])); TEAL, OURO = "#063B40", "#B08A3C"
mk = "".join(f'<mask id="mk-{k}" maskUnits="userSpaceOnUse" x="-20" y="-20" width="600" height="400"><path class="sg" id="sg-{k}" d="{LG["path"][k]}" pathLength="100" fill="none" stroke="#fff" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="100 200" stroke-dashoffset="100.5"/></mask>' for k, w in (("v1",34),("v2",30),("c",36),("g",34)))
im_ = "".join(f'<g mask="url(#mk-{k})"><image href="{LG[k]}" x="0" y="0" width="550" height="345"/></g>' for k in ("v1","v2","c","g"))
ig = '<svg width="68" height="68" viewBox="0 0 24 24"><defs><radialGradient id="igg" cx="30%" cy="107%" r="150%"><stop offset="0" stop-color="#FDF497"/><stop offset=".05" stop-color="#FDF497"/><stop offset=".45" stop-color="#FD5949"/><stop offset=".6" stop-color="#D6249F"/><stop offset=".9" stop-color="#285AEB"/></radialGradient></defs><rect width="24" height="24" rx="6.2" fill="url(#igg)"/><g fill="none" stroke="#fff" stroke-width="1.7"><rect x="4.6" y="4.6" width="14.8" height="14.8" rx="4.4"/><circle cx="12" cy="12" r="3.5"/></g><circle cx="16.3" cy="7.7" r="1" fill="#fff"/></svg>'
scene("final", f"""    <div id="f-bg" class="ab" style="width:1080px;height:1920px;background:radial-gradient(90% 60% at 50% 42%,#0F4044 0%,#0A2C30 55%,#061B1E 100%)"></div>
    <svg class="ab" id="f-ln" width="1080" height="1920" viewBox="0 0 1080 1920" fill="none" stroke="rgba(201,164,85,.35)" stroke-width="1.500"><path d="M95 1420V715a495 495 0 0 1 985-60"/><path d="M0 610 1080 470M0 1500 1080 1360"/></svg>
    <div id="f-card" class="ab" style="left:43px;top:225px;width:994px;height:1165px;border-radius:497px 497px 50px 50px;background:#E8E2D6;border:2px solid #D9C48C;box-shadow:0 40px 110px rgba(0,0,0,.45)">
      <div class="ab" style="left:36px;top:36px;width:918px;height:1089px;border-radius:459px 459px 28px 28px;border:1.500px solid rgba(196,158,78,.55)"></div>
      <svg class="ab" style="left:205px;top:150px;overflow:visible" width="550" height="345" viewBox="0 0 550 345"><defs>{mk}</defs>{im_}</svg>
      <img class="ab" id="f-nm" src="{LG['nome']}" style="left:105px;top:507px;width:780px;height:95px">
      <div class="ab" id="f-ad" style="left:40px;top:606px;width:910px;text-align:center;font-family:'MontserratV';font-weight:600;font-size:35px;line-height:45px;color:#94691F;white-space:nowrap">Especialista na compra, venda e<br>compensação tributária de precatórios</div>
      <div class="ab" id="f-dv" style="left:85px;top:722px;width:820px;height:1.500px;background:linear-gradient(90deg,transparent,{OURO} 15%,{OURO} 85%,transparent)"></div>
      <div class="ab fx" style="left:0;top:752px;width:990px;text-align:center;font:700 31px 'Inter';letter-spacing:.2em;color:#80600F">ATENDIMENTO DIRETO</div>
      <div class="ab fx" style="left:0;top:800px;width:990px;text-align:center;font-family:'PlayR';font-weight:700;font-size:70px;line-height:1.200;color:{TEAL};font-variant-numeric:lining-nums">(82) 99129-4358</div>
      <div class="ab fx" id="f-btn" style="left:165px;top:914px;width:660px;height:100px;border-radius:50px;background:{TEAL};box-shadow:0 14px 34px rgba(6,59,64,.3)">
        <div class="ab" style="left:18px;top:16px;width:68px;height:68px">{ig}</div>
        <div id="f-b1" class="ab" style="left:92px;width:556px;height:100px;display:flex;align-items:center;justify-content:center;font:600 38px 'Inter';color:#F4EDE0">Seguir @viniciuscaesar_</div>
        <div id="f-b2" class="ab" style="left:92px;width:556px;height:100px;display:flex;align-items:center;justify-content:center;gap:14px;font:600 38px 'Inter';color:#F0CF85;opacity:0">Seguindo<svg width="42" height="42" viewBox="0 0 24 24"><path d="M5 12.500l4.500 4.500L19 7.500" fill="none" stroke="#F0CF85" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
      </div>
      <div class="ab fx" style="left:0;top:1040px;width:990px;text-align:center;font:600 34px 'Inter';color:#54685F">Maceió/AL</div>
    </div>""",
f"""    tl.fromTo("#f-bg",{{opacity:0}},{{opacity:1,duration:1.0,ease:"sine.inOut"}},0);
    tl.fromTo("#f-ln",{{opacity:0}},{{opacity:1,duration:1.4,ease:"sine.inOut"}},.8);
    tl.fromTo("#f-card",{{opacity:0,y:36}},{{opacity:1,y:0,duration:1.2,ease:"sine.out"}},.55);
    tl.fromTo("#sg-v1",{{strokeDashoffset:100.5}},{{strokeDashoffset:0,duration:.58,ease:"power1.inOut"}},1.3);
    tl.fromTo("#sg-v2",{{strokeDashoffset:100.5}},{{strokeDashoffset:0,duration:.34,ease:"power2.out"}},1.86);
    tl.fromTo("#sg-c",{{strokeDashoffset:100.5}},{{strokeDashoffset:0,duration:.68,ease:"power1.inOut"}},2.18);
    tl.fromTo("#sg-g",{{strokeDashoffset:100.5}},{{strokeDashoffset:0,duration:.5,ease:"power2.out"}},2.88);
    tl.fromTo("#f-nm",{{opacity:0,y:10}},{{opacity:1,y:0,duration:1.1,ease:"sine.out"}},3.05);
    tl.fromTo("#f-ad",{{opacity:0,y:10}},{{opacity:1,y:0,duration:1.1,ease:"sine.out"}},3.85);
    tl.fromTo("#f-dv",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:1.2,ease:"sine.inOut"}},4.4);
    tl.fromTo(".fx",{{opacity:0,y:12}},{{opacity:1,y:0,duration:1.1,ease:"sine.out",stagger:.4}},4.8);
    tl.to("#f-btn",{{scale:.975,duration:.18,ease:"sine.in"}},7.95);
    tl.to("#f-btn",{{scale:1,duration:.5,ease:"sine.out"}},8.13);
    tl.to("#f-b1",{{opacity:0,duration:.35,ease:"sine.inOut"}},8.05);
    tl.to("#f-b2",{{opacity:1,duration:.5,ease:"sine.inOut"}},8.3);""",
"@font-face{font-family:'PlayR';src:url('assets/fonts/PlayfairDisplay.ttf');font-weight:400 900;}")
# ================= LEGENDAS =================
groups, cur = [], []
FN = {"o","a","os","as","um","uma","e","é","de","da","do","na","no","que","para","com","te","se","ao","essa","essas","esse","já","vai","seu","está","não","mais"}
_n = lambda w: re.sub(r"[^\wÀ-ú]", "", w).lower()
def flush():
    global cur
    if cur: groups.append(cur)
    cur = []
for x in WORDS:
    if any(a0 <= x["s"] < b0 for a0, b0 in CAP_OFF): flush(); continue
    if cur and (len(" ".join(c["w"] for c in cur + [x])) > 21 or len(cur) >= 4 or x["s"] - cur[-1]["s"] > 1.3):
        tail = []
        while len(cur) > 1 and _n(cur[-1]["w"]) in FN: tail.insert(0, cur.pop())
        flush(); cur = tail
    cur.append(x)
    if x["w"][-1] in ",.:?": flush()
flush()
KEY = {"deve","mesa","decidir","dinheiro","governo","orçamento","fila","filhos","netos","revisão","incidente","conformidade","pagamento","suspenso","pior","datas","31","dezembro","1º","fevereiro","impede","suspende","travar","antigos","união","oab","stf","julgamento","final","salva","manda","desconto","claro","calma","precatório"}
cap_html, cap_js = "", ""
for gi, g in enumerate(groups):
    spans = ""
    for wi, x in enumerate(g):
        k = re.sub(r"[^\wÀ-ú]", "", x["w"]).lower() in KEY
        spans += f'<span class="cw g{gi}w{wi}" style="{f"color:{GOLD};" if k else ""}">{esc(x["w"].upper())}</span> '
    cap_html += f'    <div class="cg" id="g{gi}">{spans.strip()}</div>\n'
    s = g[0]["s"]; e = min(g[-1]["e"] + 0.15, groups[gi + 1][0]["s"] - 0.13) if gi + 1 < len(groups) else g[-1]["e"] + 0.2
    cap_js += f'    tl.fromTo("#g{gi}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.22,ease:"power3.out"}},{s:.3f});\n'
    for wi, x in enumerate(g):
        cap_js += f'    tl.fromTo(".g{gi}w{wi}",{{opacity:.45}},{{opacity:1,duration:.1}},{x["s"]:.3f});\n'
    cap_js += f'    tl.to("#g{gi}",{{opacity:0,duration:.12}},{e:.3f});\n'
scene("captions", cap_html, "    gsap.set('.cg',{opacity:0});\n" + cap_js,
      f".cg{{position:absolute;left:130px;right:130px;top:{CAP_Y}px;text-align:center;font-family:'MontserratV';font-weight:800;font-size:54px;letter-spacing:.005em;line-height:1.12;color:{CREAM};text-shadow:0 2px 0 rgba(0,0,0,.4),0 0 10px rgba(0,0,0,.55),0 4px 22px rgba(0,0,0,.85);}}")

# ================= ÍNDICE =================
hosts = "\n".join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="{3 if c=='final' else 2}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{6 if c=='final' else 5}"></div>' for c, a, b in S)
idx = f"""<!doctype html>
<html lang="pt-BR" data-resolution="portrait" data-composition-variables='[{{"id":"instagram","type":"string","label":"Instagram","default":"@viniciuscaesar_"}},{{"id":"whatsapp","type":"string","label":"WhatsApp","default":"(82) 99129-4358"}}]'>
  <head>
    <meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      *{{margin:0;padding:0;box-sizing:border-box;}}
      html,body{{width:1080px;height:1920px;overflow:hidden;background:#000;}}
      #root{{position:relative;width:100%;height:100%;overflow:hidden;}}
      #footage{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;}}
      #leak{{position:absolute;left:-2000px;top:-200px;width:900px;height:2400px;background:linear-gradient(90deg,transparent,rgba(255,200,90,.22),rgba(255,236,200,.3),rgba(255,200,90,.22),transparent);}}
      #dim{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.12) 0%,rgba(0,0,0,0) 34%,rgba(0,0,0,0) 74%,rgba(0,0,0,.10) 100%);}}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
      <div id="dim" data-layout-ignore style="z-index:1"></div>
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="87.85" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:4"></div>
      <div id="leak" data-layout-ignore style="z-index:8"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#leak",{{x:0,rotation:14}},0);
      tl.fromTo("#leak",{{x:0}},{{x:4000,duration:1.0,ease:"power2.inOut",immediateRender:false}},17.80);
      tl.fromTo("#leak",{{x:0}},{{x:4000,duration:1.0,ease:"power2.inOut",immediateRender:false}},44.05);
      tl.fromTo("#leak",{{x:0}},{{x:4000,duration:1.0,ease:"power2.inOut",immediateRender:false}},74.05);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{P}/index.html", "w").write(idx)
print(" | ".join(" ".join(x["w"] for x in g) for g in groups)); print("cenas", len(S), "grupos", len(groups))
