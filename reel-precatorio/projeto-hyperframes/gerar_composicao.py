import sys, os, re, json, html
from PIL import ImageFont
P = sys.argv[1]
os.makedirs(f"{P}/compositions", exist_ok=True)
MONT = f"{P}/assets/fonts/Montserrat.ttf"
DUR = 55.5
def fit(text, maxw, cap, wght=900, ls=-0.02):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([wght])
    w = f.getlength(text) + ls * 100 * (len(text) - 1)
    return int(min(cap, maxw / w * 100))
esc = html.escape

BASE_CSS = """
@font-face{font-family:'MontserratV';src:url('assets/fonts/Montserrat.ttf');font-weight:100 900;}
#root{position:absolute;inset:0;font-family:'Inter',sans-serif;color:#fff;}
.band{position:absolute;left:0;right:0;top:292px;display:flex;flex-direction:column;align-items:center;text-align:center;}
.chip{display:inline-flex;align-items:center;gap:12px;padding:10px 22px;border-radius:999px;background:#F5B700;color:#2A2216;font:900 28px 'Inter';letter-spacing:.08em;}
.quiet{font:700 40px 'Inter';letter-spacing:.04em;color:#F7F0E3;text-shadow:0 4px 18px rgba(0,0,0,.6);margin-top:14px;}
.hero{font-family:'MontserratV';font-weight:900;letter-spacing:-.02em;line-height:1.02;margin-top:8px;white-space:nowrap;}
.w{display:inline-block;}
.m{display:inline-block;overflow:hidden;padding:0 .04em .08em;margin:0 -.04em -.08em;vertical-align:top;}
.wi{display:inline-block;color:#FBF5EA;text-shadow:0 6px 24px rgba(0,0,0,.55);}
.acc{background:linear-gradient(180deg,#FFE58A 0%,#F7BE12 52%,#D98A00 100%);-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none;filter:drop-shadow(0 6px 22px rgba(245,183,0,.38));}
.glass{position:relative;color:#2A2216;background:linear-gradient(165deg,rgba(252,248,240,.97),rgba(243,233,214,.95));border:2px solid rgba(214,163,30,.75);border-radius:38px;box-shadow:0 24px 60px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.9);}
.gold{color:#F5B700;}
.glass .gold{color:#A97400;}
.glass .quiet{color:rgba(42,34,22,.78);text-shadow:none;}
.glass .wi{color:#2A2216;text-shadow:none;}
.glass .acc{background:linear-gradient(180deg,#E9B21A 0%,#C88F00 55%,#9C6A00 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:none;}
"""
def scene(cid, body, js, extra_css=""):
    doc = f"""<template>
  <style>{BASE_CSS}{extra_css}</style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-layout-allow-overflow>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
    open(f"{P}/compositions/{cid}.html", "w").write(doc)

def words_html(text, pid, mask=False):
    out = []
    for i, w in enumerate(text.split()):
        acc = w.startswith("*")
        w = w.strip("*")
        inner = f'<span class="wi{" acc" if acc else ""}">{esc(w)}</span>'
        span = f'<span class="w {pid}">{inner}</span>'
        out.append(f'<span class="m">{span}</span>' if mask else span)
    return " ".join(out)

def enter(sel, t, style):
    if style == "blur":
        return f'    tl.fromTo("{sel}",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:.26,ease:"power3.out",stagger:.07}},{t:.3f});\n'
    if style == "mask":
        return f'    tl.fromTo("{sel}",{{yPercent:115}},{{yPercent:0,duration:.62,ease:"expo.out",stagger:.07}},{t:.3f});\n'
    if style == "impact":
        return (f'    tl.fromTo("{sel}",{{opacity:0,scale:1.35,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.42,ease:"expo.out",stagger:.06}},{t:.3f});\n')
    if style == "grey":
        return f'    tl.fromTo("{sel}",{{opacity:.18}},{{opacity:1,duration:.12,ease:"none",stagger:.09}},{t:.3f});\n'
    if style == "now":
        return f'    tl.set("{sel}",{{opacity:1}},0);\n'
def leave(sel, d):
    return f'    tl.to("{sel}",{{opacity:0,filter:"blur(10px)",duration:.2,ease:"power2.in",stagger:.02}},{d-0.24:.3f});\n'

def title(cid, d, quiet=None, qt=0.05, qstyle="blur", hero="", ht=0.3, hstyle="mask", sub=None, st=None, chip=None, hcap=132):
    plain = hero.replace("*", "")
    fs = fit(plain, 940, hcap)
    body = '    <div class="band">\n'
    if chip: body += f'      <div class="chip {cid}-c">{esc(chip)}</div>\n'
    if quiet: body += f'      <div class="quiet">{words_html(quiet, cid+"-q")}</div>\n'
    body += f'      <div class="hero" style="font-size:{fs}px">{words_html(hero, cid+"-h", mask=(hstyle=="mask"))}</div>\n'
    if sub: body += f'      <div class="quiet" style="margin-top:16px">{words_html(sub, cid+"-s")}</div>\n'
    body += '    </div>'
    js = ""
    if chip: js += f'    tl.fromTo(".{cid}-c",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.4,ease:"expo.out"}},0.02);\n'
    if quiet: js += enter(f".{cid}-q", qt, qstyle)
    js += enter(f".{cid}-h", ht, hstyle)
    if sub: js += enter(f".{cid}-s", st, "blur")
    js += leave(f"#root .w, #root .chip", d)
    scene(cid, body, js)

S = []  # (id, start, end)
def add(cid, a, b): S.append((cid, a, b)); return b - a

# 1 gancho
title("hook", add("hook", 0, 3.74), quiet="VOCÊ GANHOU NA JUSTIÇA", qstyle="now", hero="E AINDA NÃO *RECEBEU?*", ht=0.12, hstyle="mask")

# 2 relogio
d = add("clock", 3.74, 7.04)
fs = fit("VAI PARAR", 600, 120)
scene("clock", f"""    <div class="band" style="flex-direction:row;justify-content:center;gap:40px;top:296px;">
      <svg id="ck" width="200" height="200" viewBox="0 0 200 200" style="overflow:visible">
        <circle cx="100" cy="100" r="84" fill="rgba(250,244,232,.96)" stroke="rgba(214,163,30,.35)" stroke-width="10"/>
        <circle id="ck-arc" cx="100" cy="100" r="84" fill="none" stroke="#F5B700" stroke-width="10" stroke-linecap="round" stroke-dasharray="527.8" stroke-dashoffset="527.8" transform="rotate(-90 100 100)"/>
        <g id="ck-hand"><line x1="100" y1="100" x2="100" y2="38" stroke="#2A2216" stroke-width="9" stroke-linecap="round"/></g>
        <circle cx="100" cy="100" r="10" fill="#2A2216"/>
        <g id="ck-stop" opacity="0"><rect x="78" y="128" width="12" height="34" rx="4" fill="#FF5A4E"/><rect x="110" y="128" width="12" height="34" rx="4" fill="#FF5A4E"/></g>
      </svg>
      <div style="text-align:left;">
        <div class="quiet" style="margin-top:0">{words_html("FIQUE SABENDO: NA SEXTA,", "ck-q")}</div>
        <div class="hero" style="font-size:{int(fs*0.62)}px">{words_html("ESSE RELÓGIO", "ck-h1", True)}</div>
        <div class="hero" style="font-size:{fs}px;margin-top:0">{words_html("*VAI* *PARAR*", "ck-h2", True)}</div>
      </div>
    </div>""",
f"""    tl.fromTo("#ck",{{opacity:0,scale:.7,rotation:-30,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,rotation:0,duration:.6,ease:"expo.out"}},0.02);
    tl.fromTo("#ck-hand",{{rotation:0,svgOrigin:"100 100"}},{{rotation:330,duration:2.15,ease:"none",svgOrigin:"100 100"}},0.1);
    tl.fromTo("#ck-arc",{{strokeDashoffset:527.8}},{{strokeDashoffset:527.8*(1-330/360),duration:2.15,ease:"none"}},0.1);
    tl.to("#ck-hand",{{rotation:322,duration:.35,ease:"expo.out",svgOrigin:"100 100"}},2.25);
    tl.to("#ck-arc",{{stroke:"#FF5A4E",duration:.15}},2.25);
    tl.fromTo("#ck-stop",{{opacity:0}},{{opacity:1,duration:.15}},2.25);
    tl.fromTo("#ck",{{x:0}},{{x:10,duration:.05,yoyo:true,repeat:5,ease:"none"}},2.25);
{enter(".ck-q",0.08,"blur")}{enter(".ck-h1",0.75,"mask")}{enter(".ck-h2",1.9,"impact")}{leave("#root .w, #ck",d)}""")

# 3 mais espera
title("espera", add("espera", 7.04, 10.01), quiet="E SABE O QUE ISSO SIGNIFICA?", qstyle="grey", hero="*MAIS* *ESPERA.*", ht=1.74, hstyle="impact", hcap=170)

# 4 calendario
d = add("cal", 10.01, 15.87)
def tile(i, mon, day):
    return f"""<div class="tile cal-t{i}"><div class="mon">{mon}</div><div class="day">{day}</div></div>"""
scene("cal", f"""    <div class="band" style="top:282px;">
      <div class="glass" id="cal-card" style="width:940px;height:300px;">
        <div style="position:absolute;top:30px;left:0;right:0;text-align:center"><span class="chip" id="cal-chip"><svg width="26" height="26" viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="11" rx="2.5" fill="#2A2216"/><path d="M8 10V7a4 4 0 0 1 8 0v3" stroke="#2A2216" stroke-width="2.6" fill="none"/></svg>PRAZOS SUSPENSOS</span></div>
        <div style="position:absolute;top:104px;left:70px;">{tile(1,"DEZ","20")}</div>
        <div style="position:absolute;top:104px;right:70px;">{tile(2,"JAN","20")}</div>
        <div id="cal-line" style="position:absolute;top:184px;left:330px;width:280px;height:8px;border-radius:4px;background:repeating-linear-gradient(90deg,#F5B700 0 22px,transparent 22px 36px);transform-origin:0 50%"></div>
        <div id="cal-dot" style="position:absolute;top:174px;left:600px;width:28px;height:28px;border-radius:50%;background:#F5B700;box-shadow:0 0 24px rgba(245,183,0,.7)"></div>
      </div>
    </div>""",
f"""    tl.fromTo("#cal-card",{{opacity:0,y:-30,scale:.96}},{{opacity:1,y:0,scale:1,duration:.55,ease:"expo.out"}},0.0);
    tl.fromTo(".cal-t1",{{opacity:0,rotationX:-95,transformPerspective:700,transformOrigin:"50% 0%"}},{{opacity:1,rotationX:0,duration:.6,ease:"expo.out"}},0.25);
    tl.fromTo("#cal-line",{{scaleX:0}},{{scaleX:1,duration:.75,ease:"power2.inOut"}},0.95);
    tl.fromTo("#cal-dot",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.3,ease:"expo.out"}},1.6);
    tl.fromTo(".cal-t2",{{opacity:0,rotationX:-95,transformPerspective:700,transformOrigin:"50% 0%"}},{{opacity:1,rotationX:0,duration:.6,ease:"expo.out"}},1.6);
    tl.fromTo("#cal-chip",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.45,ease:"expo.out"}},2.55);
    tl.to("#cal-card",{{opacity:0,y:-20,filter:"blur(10px)",duration:.22,ease:"power2.in"}},{d-0.25:.3f});""",
""".tile{width:236px;height:168px;border-radius:26px;overflow:hidden;background:#fff;box-shadow:0 14px 40px rgba(0,0,0,.4);}
.mon{height:48px;background:#F5B700;color:#2A2216;font:900 28px 'Inter';letter-spacing:.12em;display:flex;align-items:center;justify-content:center;}
.day{height:120px;display:flex;align-items:center;justify-content:center;color:#2A2216;font-family:'MontserratV';font-weight:900;font-size:90px;letter-spacing:-.03em;}""")

# 5 preso na fila
title("fila", add("fila", 15.87, 17.18), quiet="SEU DINHEIRO CONTINUA", qstyle="blur", qt=0.0, hero="PRESO NA *FILA.*", ht=0.08, hstyle="mask")

# 6 regra geral
d = add("regra", 17.18, 24.44)
fs = fit("1º DE FEVEREIRO", 820, 112)
scene("regra", f"""    <div class="band" style="top:278px;">
      <div class="glass" id="rg-card" style="width:940px;height:360px;display:flex;flex-direction:column;align-items:center;padding-top:30px;">
        <span class="chip" id="rg-chip">REGRA GERAL</span>
        <div class="quiet" style="margin-top:20px;font-size:36px">{words_html("PRECATÓRIO APRESENTADO ATÉ", "rg-q")}</div>
        <div class="hero" style="font-size:{fs}px;margin-top:4px">{words_html("*1º* *DE* *FEVEREIRO*", "rg-h", True)}</div>
        <div id="rg-row" style="margin-top:18px;display:flex;align-items:center;gap:16px;font:800 34px 'Inter';letter-spacing:.02em;">
          <svg width="40" height="40" viewBox="0 0 24 24"><path d="M4 12h14M13 6l6 6-6 6" stroke="#A97400" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
          <span>SÓ ENTRA NO ORÇAMENTO DO <span class="gold">ANO SEGUINTE</span></span>
        </div>
      </div>
    </div>""",
f"""    tl.fromTo("#rg-card",{{opacity:0,y:-30,scale:.96}},{{opacity:1,y:0,scale:1,duration:.55,ease:"expo.out"}},0.0);
    tl.fromTo("#rg-chip",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.4,ease:"expo.out"}},0.2);
{enter(".rg-q",0.85,"blur")}{enter(".rg-h",2.62,"mask")}    tl.fromTo("#rg-row",{{opacity:0,x:-40,filter:"blur(8px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},3.75);
    tl.to("#rg-card",{{opacity:0,y:-20,filter:"blur(10px)",duration:.22,ease:"power2.in"}},{d-0.25:.3f});""")

# 7 mais um ano
title("ano", add("ano", 24.44, 29.13), quiet="VOCÊ GANHOU, MAS PODE PASSAR", hero="*MAIS* *UM* *ANO*", ht=1.5, hstyle="impact", sub="SEM VER ESSE DINHEIRO", st=3.05, hcap=150)
# 8 a fila decidir
title("decidir", add("decidir", 29.13, 33.29), quiet="VOCÊ VAI DEIXAR", qstyle="grey", hero="A *FILA* DECIDIR?", ht=0.75, hstyle="mask", sub="QUANDO VOCÊ USA O QUE JÁ É SEU?", st=1.9)
# 9 quem antecipa
title("antecipa", add("antecipa", 33.29, 35.53), chip="QUEM ANTECIPA", hero="FAZ O *CONTRÁRIO*", ht=0.62, hstyle="blur")

# 10 checklist
d = add("lista", 35.53, 44.58)
items = [("Cede o precatório", 0.06), ("Recebe um valor agora", 1.5), ("Deságio negociado antes", 3.47), ("Quem compra assume a espera", 5.67)]
rows = "".join(f"""        <div class="row" id="ls-r{i}" style="top:{108+i*62}px"><svg width="46" height="46" viewBox="0 0 46 46"><circle cx="23" cy="23" r="20" fill="none" stroke="rgba(42,34,22,.25)" stroke-width="3"/><circle class="ls-fill" id="ls-f{i}" cx="23" cy="23" r="20" fill="#F5B700"/><path id="ls-k{i}" d="M13 23.5l7 7 13-14" fill="none" stroke="#2A2216" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="30" stroke-dashoffset="30"/></svg><span>{esc(t)}</span></div>\n""" for i, (t, _) in enumerate(items))
js = '    tl.fromTo("#ls-card",{opacity:0,y:-30,scale:.96},{opacity:1,y:0,scale:1,duration:.55,ease:"expo.out"},0.0);\n'
js += '    tl.fromTo("#ls-chip",{opacity:0,scale:.8},{opacity:1,scale:1,duration:.4,ease:"expo.out"},0.15);\n'
for i, (_, t) in enumerate(items):
    js += f'    tl.fromTo("#ls-r{i}",{{opacity:0,x:-30,filter:"blur(8px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{t+0.1:.3f});\n'
    js += f'    tl.fromTo("#ls-f{i}",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:.35,ease:"back.out(1.6)"}},{t+0.25:.3f});\n'
    js += f'    tl.fromTo("#ls-k{i}",{{strokeDashoffset:30}},{{strokeDashoffset:0,duration:.25,ease:"power2.out"}},{t+0.42:.3f});\n'
js += f'    tl.to("#ls-card",{{opacity:0,y:-20,filter:"blur(10px)",duration:.22,ease:"power2.in"}},{d-0.25:.3f});\n'
scene("lista", f"""    <div class="band" style="top:278px;">
      <div class="glass" id="ls-card" style="width:940px;height:376px;">
        <div style="position:absolute;top:28px;left:0;right:0;text-align:center"><span class="chip" id="ls-chip">QUEM ANTECIPA</span></div>
{rows}      </div>
    </div>""", js, """.row{position:absolute;left:96px;display:flex;align-items:center;gap:22px;font:700 38px 'Inter';color:#2A2216;}""")

# 11 escolha
title("escolha", add("escolha", 44.58, 47.30), quiet="SE O SEU JÁ VIROU PRECATÓRIO,", hero="A ESCOLHA É *SIMPLES*", ht=1.3, hstyle="mask")

# 12 versus
d = add("versus", 47.30, 49.80)
scene("versus", f"""    <div class="band" style="top:296px;flex-direction:row;justify-content:center;gap:0;">
      <div class="glass vs" id="vs-l"><div class="vq">ESPERAR</div><div class="vh">ANOS</div><div id="vs-x" style="position:absolute;left:60px;right:60px;top:160px;height:8px;border-radius:4px;background:#FF5A4E;transform-origin:0 50%"></div></div>
      <div id="vs-or">OU</div>
      <div class="glass vs" id="vs-r" style="border-color:rgba(245,183,0,.6)"><div id="vs-fill"></div><div class="vq" style="position:relative;color:#2A2216">RESOLVER</div><div class="vh" style="position:relative;color:#2A2216">AGORA</div></div>
    </div>""",
f"""    tl.fromTo("#vs-l",{{opacity:0,x:-60,filter:"blur(10px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},0.0);
    tl.fromTo("#vs-or",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.4,ease:"expo.out"}},0.45);
    tl.fromTo("#vs-r",{{opacity:0,x:60,filter:"blur(10px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},0.85);
    tl.fromTo("#vs-fill",{{clipPath:"inset(0 100% 0 0 round 38px)"}},{{clipPath:"inset(0 0% 0 0 round 38px)",duration:.45,ease:"power3.inOut"}},1.0);
    tl.to("#vs-l",{{opacity:.72,duration:.3}},1.1);
    tl.fromTo("#vs-x",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"power3.out"}},1.1);
    tl.to("#vs-r",{{scale:1.04,duration:.35,ease:"expo.out"}},1.2);
    tl.to("#vs-l, #vs-r, #vs-or",{{opacity:0,filter:"blur(10px)",duration:.2,ease:"power2.in"}},{d-0.24:.3f});""",
""".vs{width:446px;height:250px;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;}
.vq{font:800 36px 'Inter';letter-spacing:.06em;color:rgba(42,34,22,.75);}
.vh{font-family:'MontserratV';font-weight:900;font-size:86px;letter-spacing:-.03em;line-height:1;color:#2A2216;}
#vs-fill{position:absolute;inset:0;background:linear-gradient(160deg,#FFE27A,#F5B700 55%,#E09A00);}
#vs-or{position:relative;width:84px;height:84px;margin:83px -34px 0;z-index:5;border-radius:50%;background:#2A2216;color:#F7F0E3;font:900 30px 'Inter';display:flex;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,0,0,.45);}""")

# 13 final
d = add("final", 49.80, DUR)
ig = '<svg width="46" height="46" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="#A97400" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="#A97400" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.2" fill="#A97400"/></svg>'
wa = '<svg width="46" height="46" viewBox="0 0 24 24"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z" fill="none" stroke="#A97400" stroke-width="2" stroke-linejoin="round"/><path d="M9 8.5c0 3.6 2.9 6.5 6.5 6.5l1-1.6-2-1-1 .9a5 5 0 0 1-2.8-2.8l.9-1-1-2z" fill="#A97400"/></svg>'
bub = '<svg width="30" height="30" viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z" fill="#2A2216"/></svg>'
fs1 = fit("EM QUE ETAPA", 820, 124)
scene("final", f"""    <div id="fn-scrim" style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(16,12,6,.5) 0%,rgba(16,12,6,.78) 45%,rgba(16,12,6,.88) 100%)"></div>
    <div style="position:absolute;left:0;right:0;top:400px;display:flex;justify-content:center;">
      <div class="glass" id="fn-card" style="width:940px;height:700px;display:flex;flex-direction:column;align-items:center;padding-top:56px;">
        <span class="chip" id="fn-chip">{bub}ME RESPONDE AQUI NOS COMENTÁRIOS</span>
        <div class="hero" style="font-size:{fs1}px;margin-top:34px">{words_html("EM QUE ETAPA", "fn-h1", True)}</div>
        <div class="hero" style="font-size:{fs1}px;margin-top:0">{words_html("*VOCÊ* *ESTÁ?*", "fn-h2", True)}</div>
        <div id="fn-div" style="width:640px;height:2px;margin-top:40px;background:linear-gradient(90deg,transparent,rgba(169,116,0,.55),transparent)"></div>
        <div class="ct" id="fn-ig">{ig}<span data-var-text="instagram">@viniciuscaesar_</span></div>
        <div class="ct" id="fn-wa">{wa}<span data-var-text="whatsapp">(82) 99129-4358</span></div>
      </div>
    </div>""",
f"""    tl.fromTo("#fn-scrim",{{opacity:0}},{{opacity:1,duration:.6,ease:"power2.inOut"}},0.0);
    tl.fromTo("#fn-card",{{opacity:0,y:60,scale:.94}},{{opacity:1,y:0,scale:1,duration:.7,ease:"expo.out"}},0.15);
    tl.fromTo("#fn-chip",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.45,ease:"expo.out"}},0.35);
{enter(".fn-h1",0.5,"mask")}{enter(".fn-h2",0.75,"mask")}    tl.fromTo("#fn-div",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"power2.inOut"}},1.4);
    tl.fromTo("#fn-ig",{{opacity:0,y:24,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},2.1);
    tl.fromTo("#fn-wa",{{opacity:0,y:24,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},2.35);
""",
""".ct{margin-top:30px;display:flex;align-items:center;gap:20px;font:800 50px 'Inter';letter-spacing:.01em;color:#2A2216;}
#fn-ig{margin-top:40px;}""")

# ---------- legendas ----------
phr = [
 (0.19, 3.37, "Você ganhou na justiça e ainda não recebeu seu precatório?"),
 (3.74, 6.32, "Fique sabendo que sexta esse relógio vai parar."),
 (7.04, 8.49, "E sabe o que isso significa?"),
 (8.80, 9.71, "Mais espera."),
 (10.01, 12.40, "De 20 de dezembro a 20 de janeiro"),
 (12.54, 15.57, "os prazos ficam suspensos e o seu dinheiro continua"),
 (15.87, 16.78, "preso na fila."),
 (17.18, 19.69, "Na regra geral, o precatório apresentado até"),
 (19.86, 24.16, "1º de fevereiro só entra no orçamento do ano seguinte. Ou seja,"),
 (24.44, 28.70, "você ganhou, mas pode passar mais um ano sem ver esse dinheiro."),
 (29.13, 33.03, "Você vai deixar a fila decidir quando você usa o que já é seu?"),
 (33.29, 35.29, "Quem antecipa faz o contrário."),
 (35.53, 36.85, "Cede o precatório,"),
 (37.03, 41.64, "recebe um valor agora, com deságio negociado antes, e quem compra"),
 (41.73, 44.02, "assume a espera no lugar dele."),
 (44.58, 47.09, "Se o seu já virou precatório, a escolha é simples:"),
 (47.30, 49.40, "esperar anos ou resolver agora?"),
]
KEY = {"justiça","recebeu","precatório","relógio","parar","espera","suspensos","dinheiro","fila","fevereiro","orçamento","ano","antecipa","contrário","cede","agora","deságio","simples","anos","etapa"}
def norm(w): return re.sub(r"[^\wçãõáéíóúâêôà]", "", w.lower())
def syl(w):
    w = norm(w); n = len(re.findall(r"[aeiouáéíóúâêôãõà]+", w))
    return max(1, n) + 0.35
words = []
for a, b, text in phr:
    ws = text.split(); tot = sum(syl(w) for w in ws); t = a
    for w in ws:
        d = (b - a) * syl(w) / tot; words.append({"text": w, "start": round(t, 3), "end": round(t + d, 3), "brk": w[-1] in ",.?:"}); t += d
    words[-1]["brk"] = True
groups = []; cur = []
for w in words:
    cur.append(w)
    if w["brk"] or len(cur) >= 3 or len(" ".join(x["text"] for x in cur)) >= 17:
        groups.append(cur); cur = []
if cur: groups.append(cur)
# junta palavra solta
g2 = []
for g in groups:
    if g2 and len(g) == 1 and not g2[-1][-1]["brk"] and len(" ".join(x["text"] for x in g2[-1] + g)) <= 22: g2[-1] += g
    else: g2.append(g)
groups = g2
cap_body = []; cjs = ""; prev_end = 0
for gi, g in enumerate(groups):
    a = g[0]["start"]; b = g[-1]["end"]
    nxt = groups[gi + 1][0]["start"] - 0.05 if gi + 1 < len(groups) else b + 0.3
    end = min(b + 0.25, nxt)
    spans = " ".join(f'<span class="cw{" ck" if norm(w["text"]) in KEY else ""}" id="cw{gi}_{k}">{esc(w["text"].upper())}</span>' for k, w in enumerate(g))
    cap_body.append(f'    <div class="cg" id="cg{gi}"><div class="cb">{spans}</div></div>')
    s0 = max(0, a - 0.05, prev_end)
    prev_end = end
    cjs += f'    tl.fromTo("#cg{gi}",{{opacity:0,y:16,scale:.96}},{{opacity:1,y:0,scale:1,duration:.16,ease:"power3.out"}},{s0:.3f});\n'
    for k, w in enumerate(g):
        ck = norm(w["text"]) in KEY
        cjs += f'    tl.fromTo("#cw{gi}_{k}",{{color:"rgba(42,34,22,0.35)",backgroundColor:"rgba(245,183,0,0)"}},{{color:"#2A2216",backgroundColor:"{"rgba(245,183,0,1)" if ck else "rgba(245,183,0,0)"}",duration:.1,ease:"none"}},{w["start"]:.3f});\n'
        if ck: cjs += f'    tl.fromTo("#cw{gi}_{k}",{{scale:1}},{{scale:1.1,duration:.12,ease:"power2.out",yoyo:true,repeat:1}},{w["start"]:.3f});\n'
    cjs += f'    tl.to("#cg{gi}",{{opacity:0,duration:.1,ease:"power2.in"}},{end-0.1:.3f});\n    tl.set("#cg{gi}",{{opacity:0,visibility:"hidden"}},{end:.3f});\n'
scene("captions", "\n".join(cap_body), cjs, """
.cg{position:absolute;left:0;right:0;top:1385px;display:flex;justify-content:center;opacity:0;}
.cb{display:inline-block;padding:12px 14px 14px;border-radius:22px;background:linear-gradient(165deg,rgba(252,248,240,.97),rgba(243,233,214,.96));border:2px solid rgba(214,163,30,.6);box-shadow:0 12px 30px rgba(0,0,0,.3);font:900 60px 'Inter';letter-spacing:-.005em;line-height:1.1;white-space:nowrap;}
.cw{display:inline-block;margin:0 .06em;padding:0 .1em;border-radius:12px;color:rgba(42,34,22,.35);}""")
json.dump(words, open(f"{P}/assets/words.json", "w"), ensure_ascii=False, indent=0)

# ---------- punch-ins da camera (wrapper) ----------
cam = [(0,1.0,"h"),(3.74,1.12,"h"),(7.04,1.0,"h"),(8.80,1.16,"h"),(10.01,1.05,"s"),(15.87,1.12,"h"),(17.00,1.05,"h"),(24.44,1.0,"h"),(26.0,1.12,"h"),(28.90,1.0,"h"),(30.0,1.1,"h"),(33.29,1.0,"h"),(35.53,1.06,"s"),(41.73,1.14,"h"),(44.58,1.0,"h"),(45.9,1.1,"h"),(47.30,1.04,"h"),(49.80,1.0,"s")]
camjs = ""
for t, z, k in cam:
    if k == "h": camjs += f'      tl.set("#cam",{{scale:{z}}},{t});\n'
    else: camjs += f'      tl.to("#cam",{{scale:{z},duration:.7,ease:"power2.inOut"}},{t});\n'
hosts = "\n".join(f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:5"></div>' for cid, a, b in S)
idx = f"""<!doctype html>
<html lang="pt-BR" data-resolution="portrait" data-composition-variables='[{{"id":"instagram","type":"string","label":"Instagram","default":"@viniciuscaesar_"}},{{"id":"whatsapp","type":"string","label":"WhatsApp","default":"(82) 99129-4358"}}]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:100%; height:100%; overflow:hidden; }}
      #cam {{ position:absolute; inset:0; transform-origin:50% 20%; }}
      #footage {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam">
        <video id="footage" class="clip" src="assets/clean.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
      </div>
      <audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="5" data-volume="1"></audio>
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="49.8" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:4"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{camjs}      tl.set("#cam",{{scale:1.0}},{DUR - 0.01});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{P}/index.html", "w").write(idx)
print("scenes:", len(S), "caption groups:", len(groups))
