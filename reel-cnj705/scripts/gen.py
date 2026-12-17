import sys, os, json, html, random, re
from PIL import ImageFont
P = sys.argv[1]
os.makedirs(f"{P}/compositions", exist_ok=True)
MONT = f"{P}/assets/fonts/Montserrat.ttf"
OFF = 1.45
DUR = 50.5
GOLD, CREAM, INK = "#F5B700", "#F7F0E3", "#2A2216"
esc = html.escape

def fit(text, maxw, cap, wght=900, ls=-0.02):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([wght])
    w = f.getlength(text) + ls * 100 * (len(text) - 1)
    return int(min(cap, maxw / w * 100))
def textw(text, fs, wght=900, ls=-0.02):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([wght])
    return (f.getlength(text) + ls * 100 * (len(text) - 1)) * fs / 100

# ---------------- fala e tempos de palavra ----------------
SEGS = [
 (1.72, 4.87, "Antecipar precatório ficou mais seguro a partir de hoje."),
 (5.50, 10.78, "Entrou em vigor a Resolução 705 do CNJ, que organizou a cessão de precatórios"),
 (10.97, 12.01, "do Brasil inteiro."),
 (12.41, 13.05, "Agora a operação"),
 (13.20, 14.60, "tem um quadro econômico bem claro,"),
 (14.75, 16.35, "mostrando o valor do crédito,"),
 (16.76, 17.51, "deságio,"),
 (17.75, 19.78, "custos e quanto você recebe líquido,"),
 (19.96, 21.45, "antes de assinar qualquer coisa."),
 (21.88, 23.66, "Também tem conferência do tabelião,"),
 (23.93, 26.55, "verificação se existe acordo direto vigente"),
 (26.90, 29.08, "e pagamento direto na conta do titular."),
 (29.62, 30.45, "Para quem ganhou"),
 (30.65, 33.66, "na Justiça e está cansado de esperar anos na fila."),
 (33.75, 36.10, "Isso traz mais confiança para avaliar"),
 (36.22, 37.83, "a antecipação com calma"),
 (37.94, 41.25, "e comparar as propostas pelo valor que realmente entra no bolso."),
 (42.00, 44.15, "O seu já virou precatório ou ainda não?"),
 (44.50, 46.95, "Responde aqui que eu te explico o próximo passo."),
]
SPECIAL = {"705": 5, "CNJ,": 3, "CNJ": 3}
def syl(w):
    if w in SPECIAL: return SPECIAL[w]
    return max(1, len(re.findall(r"[aeiouáéíóúâêôãõà]+", w.lower())))
WORDS = []
for a, b, txt in SEGS:
    ws = txt.split(); wt = [syl(w) + 0.35 for w in ws]; tot = sum(wt); t = a
    for w, k in zip(ws, wt):
        d = (b - a) * k / tot
        WORDS.append({"w": w, "s": round(t - OFF, 3), "e": round(t + d - OFF, 3)}); t += d
def wt(word, after=0.0):
    for x in WORDS:
        if x["s"] >= after - 1e-6 and re.sub(r"[^\wÀ-ú]", "", x["w"]).lower() == word.lower():
            return x["s"]
    raise KeyError(word)


# ================= SISTEMA VISUAL (versão refinada) =================
GOLD, CREAM, INK = "#E9B949", "#F4EDE0", "#1A140C"
GRAD = "linear-gradient(180deg,#F8E3A6 0%,#E9B949 55%,#C98F24 100%)"
CAP_Y = 1285

BASE_CSS = f"""
@font-face{{font-family:'MontserratV';src:url('assets/fonts/Montserrat.ttf');font-weight:100 900;}}
@font-face{{font-family:'PlayfairV';src:url('assets/fonts/PlayfairDisplay-Italic.ttf');font-weight:400 900;font-style:italic;}}
#root{{position:absolute;inset:0;font-family:'Inter',sans-serif;color:{CREAM};}}
.c{{position:absolute;left:0;right:0;text-align:center;}}
.lab{{font:600 32px 'Inter';letter-spacing:.24em;color:{CREAM};white-space:nowrap;text-shadow:0 2px 14px rgba(0,0,0,.65);}}
.H{{font-family:'MontserratV';font-weight:800;letter-spacing:-.015em;line-height:1;white-space:nowrap;}}
.it{{font-family:'PlayfairV';font-style:italic;font-weight:500;white-space:nowrap;}}
.w{{display:inline-block;}}
.m{{display:inline-block;overflow:hidden;vertical-align:top;padding:0 .04em .08em;margin:0 -.04em -.08em;}}
.acc{{background:{GRAD};-webkit-background-clip:text;background-clip:text;color:transparent;}}
.pill{{display:inline-flex;align-items:center;gap:14px;padding:14px 30px;border-radius:999px;border:1.5px solid rgba(233,185,73,.75);background:rgba(14,11,7,.55);color:{CREAM};font:600 30px 'Inter';letter-spacing:.2em;white-space:nowrap;}}
.dot{{width:12px;height:12px;border-radius:50%;background:{GOLD};box-shadow:0 0 14px {GOLD};}}
.panel{{position:absolute;background:linear-gradient(160deg,rgba(26,21,14,.78),rgba(10,8,5,.70));border:1.5px solid rgba(233,185,73,.42);border-radius:26px;box-shadow:0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,240,200,.08);}}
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
def rise(sel, t, d=.8, st=.06): return f'    tl.fromTo("{sel}",{{yPercent:105}},{{yPercent:0,duration:{d},ease:"expo.out",stagger:{st}}},{t:.3f});\n'
def soft(sel, t, d=.7): return f'    tl.fromTo("{sel}",{{opacity:0,scale:.97,filter:"blur(6px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{t:.3f});\n'
def hair(sel, t, d=.8): return f'    tl.fromTo("{sel}",{{scaleX:0}},{{scaleX:1,duration:{d},ease:"power3.inOut"}},{t:.3f});\n'
def out_(sel, t, d=.35): return f'    tl.to("{sel}",{{opacity:0,y:-10,duration:{d},ease:"power2.in"}},{t:.3f});\n'
def lab_words(cls, n, times): return "".join(fade(f".{cls}-{i}", t, .5, 8) for i, t in zip(range(n), times))
def check_svg(i, size=34):
    return f'''<svg width="{size}" height="{size}" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10.6" fill="none" stroke="{GOLD}" stroke-width="1.4" opacity=".55"/><path class="ckp" id="ckp{i}" d="M7 12.4l3.3 3.3L17.2 8.6" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="16" stroke-dashoffset="16"/></svg>'''
def draw(sel, t, d=.45): return f'    tl.fromTo("{sel}",{{strokeDashoffset:16}},{{strokeDashoffset:0,duration:{d},ease:"power2.out"}},{t:.3f});\n'

S = []
def add(cid, a, b): S.append((cid, a, b)); return a, b - a
CAP_ON = []

# ================= 1 GANCHO =================
a, d = add("hook", 0, 3.95)
fsB = fit("SEGURO", 930, 320, 800)
topB = 700 - int(fsB * 0.86)
t_ant, t_pre, t_fic, t_mai, t_seg, t_apa = [wt(x) for x in ("Antecipar", "precatório", "ficou", "mais", "seguro", "partir")]
scene("hook", f"""    <div class="c lab" style="top:300px">{W("ANTECIPAR PRECATÓRIO FICOU MAIS", "h1")}</div>
    <div class="c" style="top:356px"><div class="hair" id="h-hair" style="width:420px;margin:0 auto;background:linear-gradient(90deg,rgba(233,185,73,0),{GOLD},rgba(233,185,73,0));transform-origin:50% 50%"></div></div>
    <div class="c H" style="top:{topB}px;font-size:{fsB}px;filter:drop-shadow(0 12px 30px rgba(0,0,0,.5))">{W("SEGURO", "hb", True, True)}</div>
    <div class="c" style="top:{CAP_Y}px"><span class="pill" id="hchip"><span class="dot"></span>A PARTIR DE HOJE</span></div>""",
 f"""    tl.set(".h1",{{opacity:0}},0);
{lab_words('h1', 4, [max(.05, t_ant-.1), t_pre, t_fic, t_mai])}{hair('#h-hair', .2, 1.0)}    tl.fromTo(".hb",{{yPercent:105}},{{yPercent:0,duration:.9,ease:"expo.out"}},0.0);
{soft('#hchip', t_apa-0.15)}    tl.to(".hb",{{yPercent:105,duration:.45,ease:"power3.in"}},{d-0.5:.3f});
{out_('.h1,#h-hair,#hchip', d-0.4)}""")

# ================= 2 EM VIGOR / 705 =================
a, d = add("vigor", 3.95, 10.8)
L = lambda t: t - a
t_ent, t_vig0, t_res, t_705, t_bra = wt("Entrou"), wt("vigor"), wt("Resolução"), wt("705"), wt("Brasil")
fs7 = fit("705", 680, 360, 800)
top7 = 712 - int(fs7 * 0.86)
roll = ""
for i, dg in enumerate("705"):
    seq = "".join((f'<div class="acc" data-layout-ignore style="height:{fs7}px">{k}</div>' if j<10 else f'<div class="acc" style="height:{fs7}px">{k}</div>') for j, k in enumerate(list(range(10)) + [int(dg)]))
    roll += f'<span class="m" style="height:{fs7}px;line-height:1;padding:0;margin:0"><span class="w r{i}" style="display:block">{seq}</span></span>'
rings = "".join(f'<div class="ring ab" style="left:540px;top:540px;width:20px;height:20px;border:1.5px solid rgba(233,185,73,.7);border-radius:50%;"></div>' for _ in range(3))
fsV = fit("VIGOR", 700, 170, 800)
scene("vigor", f"""    <div id="v-g1">
      <div class="c lab" style="top:300px">{W("ENTROU EM", "v1")}</div>
      <div class="c H" style="top:356px;font-size:{fsV}px">{W("*VIGOR*", "v2", True)}</div>
    </div>
    <div class="c" style="top:258px"><span class="pill" id="v-pill" style="font-size:28px;padding:10px 24px"><span class="dot"></span>EM VIGOR</span></div>
    <div class="c lab" id="v-res" style="top:{top7-62}px">{W("RESOLUÇÃO CNJ Nº", "vr")}</div>
    <div id="v-band" class="ab" style="left:0;top:250px;width:1080px;height:760px;overflow:hidden">{rings}</div>
    <div class="c H" style="top:{top7}px;font-size:{fs7}px;filter:drop-shadow(0 12px 34px rgba(0,0,0,.55))">{roll}</div>""",
 f"""    tl.set(".v1,.vr,#v-pill",{{opacity:0}},0);
{lab_words('v1', 2, [max(.05, L(t_ent)-.05), L(t_ent)+.2])}{rise('.v2', L(t_vig0)-0.15, .9)}    tl.to("#v-g1",{{opacity:0,y:-30,duration:.4,ease:"power2.in"}},{L(t_res)-0.45:.3f});
{soft('#v-pill', L(t_res)-0.1, .6)}{lab_words('vr', 3, [L(t_res), L(t_705)-0.45, L(t_705)-0.3])}""" + "".join(
 f'    tl.fromTo(".r{i}",{{y:0}},{{y:-{fs7*10},duration:{1.1+i*0.2:.2f},ease:"expo.out"}},{L(t_705)-0.35:.3f});\n' for i in range(3)) +
 f"""    tl.set(".r0,.r1,.r2",{{opacity:0}},0);
    tl.fromTo(".r0,.r1,.r2",{{opacity:0}},{{opacity:1,duration:.25}},{L(t_705)-0.35:.3f});
    tl.set(".ring",{{xPercent:-50,yPercent:-50,opacity:0}},0);
    tl.fromTo(".ring",{{width:20,height:20,opacity:.7}},{{width:1400,height:1400,opacity:0,duration:2.2,ease:"power2.out",stagger:.45}},{L(t_bra)-0.15:.3f});
    tl.to(".r0,.r1,.r2",{{yPercent:25,opacity:0,duration:.45,ease:"power3.in"}},{d-0.5:.3f});
{out_('#v-res,#v-pill', d-0.4)}""")
CAP_ON.append((t_res - 0.05, 10.56))

# ================= 3 QUADRO ECONÔMICO =================
a, d = add("quadro", 10.8, 18.5)
L = lambda t: t - a
t_tem, t_bem, t_val, t_des, t_cus, t_rec = wt("tem"), wt("bem"), wt("valor"), wt("deságio"), wt("custos"), wt("recebe")
rows = [("Valor do crédito", t_val), ("Deságio", t_des), ("Custos", t_cus)]
rhtml = ""
for i, (lab, _) in enumerate(rows):
    y = 150 + i * 66
    rhtml += f'''<div class="row ab" id="qr{i}" style="left:46px;top:{y}px;width:848px;height:66px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(244,237,224,.12)">
      <span style="font:500 36px 'Inter';letter-spacing:.01em;color:{CREAM}">{lab}</span>
      <span style="display:flex;align-items:center;gap:18px"><span style="width:150px;height:6px;border-radius:3px;background:rgba(244,237,224,.16)"></span>{check_svg(i, 32)}</span></div>'''
rhtml += f'''<div class="row ab" id="qr3" style="left:46px;top:{150+3*66+18}px;width:848px;height:70px;display:flex;align-items:center;justify-content:space-between">
      <span class="H acc" style="font-size:46px">Você recebe líquido</span>
      <span style="width:220px;height:8px;border-radius:4px;background:{GOLD};box-shadow:0 0 18px rgba(233,185,73,.6)"></span></div>'''
scene("quadro", f"""    <div class="panel" id="q-card" style="left:70px;top:282px;width:940px;height:470px;">
      <div class="lab" style="position:absolute;left:46px;top:42px;font-size:30px;color:{GOLD}">QUADRO ECONÔMICO</div>
      <div class="it" id="q-bem" style="position:absolute;right:46px;top:30px;font-size:44px;color:{CREAM}">bem claro</div>
      <div class="hair ab" id="q-hair" style="left:46px;top:104px;width:848px"></div>
      {rhtml}
    </div>""",
 f"""    tl.fromTo("#q-card",{{opacity:0,y:30,scale:.98}},{{opacity:1,y:0,scale:1,duration:.8,ease:"expo.out"}},{L(t_tem)-0.15:.3f});
{hair('#q-hair', L(t_tem)+0.1)}    tl.set(".row,#q-bem",{{opacity:0}},0);
{soft('#q-bem', L(t_bem)-0.05, .6)}""" + "".join(fade(f"#qr{i}", L(t)-0.08, .55, 14) + draw(f"#ckp{i}", L(t)+0.2) for i, (_, t) in enumerate(rows)) +
 fade("#qr3", L(t_rec)-0.25, .7, 18) +
 f"""    tl.to("#q-card",{{opacity:0,y:-24,duration:.35,ease:"power2.in"}},{d-0.38:.3f});""")

# ================= 4 ANTES DE ASSINAR =================
a, d = add("assinar", 18.5, 20.3)
L = lambda t: t - a
t_ass, t_qq = wt("assinar"), wt("qualquer")
fsA = fit("ASSINAR", 860, 170, 800)
sig = "M40 120 C 70 40, 110 40, 120 100 S 150 160, 180 90 C 200 40, 230 60, 225 110 C 222 150, 260 140, 290 80 C 305 50, 330 60, 335 100 C 340 130, 380 120, 420 70 L 470 60"
scene("assinar", f"""    <div class="c lab" style="top:290px">{W("ANTES DE", "a1")}</div>
    <div class="c H" style="top:344px;font-size:{fsA}px">{W("*ASSINAR*", "a2", True)}</div>
    <div class="c it" id="a-qq" style="top:{344+fsA+14}px;font-size:64px;color:{CREAM};text-shadow:0 4px 20px rgba(0,0,0,.6)">qualquer coisa.</div>
    <div class="ab" id="a-sig" style="left:300px;top:{CAP_Y-10}px;width:480px;height:190px">
      <svg width="480" height="190" viewBox="0 0 520 200" style="overflow:visible"><path id="a-path" d="{sig}" fill="none" stroke="{GOLD}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1400" stroke-dashoffset="1400"/>
      <line x1="20" y1="168" x2="500" y2="168" stroke="rgba(244,237,224,.45)" stroke-width="1.5"/></svg></div>""",
 f"""    tl.set(".a1,#a-qq",{{opacity:0}},0);
{lab_words('a1', 2, [0.05, 0.15])}{rise('.a2', max(0.1, L(t_ass)-0.25))}{fade('#a-qq', L(t_qq)-0.1, .6)}    tl.fromTo("#a-sig",{{opacity:0}},{{opacity:1,duration:.3}},0.25);
    tl.fromTo("#a-path",{{strokeDashoffset:1400}},{{strokeDashoffset:0,duration:1.2,ease:"power1.inOut"}},0.3);
{out_('#root .w, #a-qq, #a-sig', d-0.32, .3)}""")

# ================= 5 CHECKLIST =================
a, d = add("check", 20.3, 28.0)
L = lambda t: t - a
t_con, t_tab, t_ver, t_vig, t_pag, t_tit = wt("conferência"), wt("tabelião"), wt("verificação"), wt("vigente"), wt("pagamento"), wt("titular")
items = [("Conferência do tabelião", t_con, t_tab + 0.3), ("Verificação de acordo direto vigente", t_ver, t_vig + 0.4), ("Pagamento na conta do titular", t_pag, t_tit + 0.4)]
ih = ""
for i, (lab, _, _) in enumerate(items):
    ih += f'''<div class="itm ab" id="ci{i}" style="left:46px;top:{124+i*76}px;width:848px;height:76px;display:flex;align-items:center;gap:22px;border-bottom:{'1px solid rgba(244,237,224,.12)' if i<2 else 'none'}">
      {check_svg(10+i, 40)}<span style="font:500 35px 'Inter';letter-spacing:.005em;color:{CREAM};white-space:nowrap">{lab}</span></div>'''
scene("check", f"""    <div class="panel" id="c-card" style="left:70px;top:282px;width:940px;height:380px;">
      <div class="lab" style="position:absolute;left:46px;top:42px;font-size:30px;color:{GOLD}">TAMBÉM TEM</div>
      <div class="lab" style="position:absolute;right:46px;top:42px;font-size:28px;color:rgba(244,237,224,.6)">RES. 705/2026</div>
      <div class="hair ab" id="c-hair" style="left:46px;top:100px;width:848px"></div>
      {ih}
    </div>""",
 f"""    tl.fromTo("#c-card",{{opacity:0,y:30,scale:.98}},{{opacity:1,y:0,scale:1,duration:.8,ease:"expo.out"}},0.05);
{hair('#c-hair', 0.3)}    tl.set(".itm",{{opacity:0}},0);
""" + "".join(fade(f"#ci{i}", max(.35, L(s)-0.08), .55, 14) + draw(f"#ckp{10+i}", L(e), .5) for i, (_, s, e) in enumerate(items)) +
 f"""    tl.to("#c-card",{{opacity:0,y:-24,duration:.35,ease:"power2.in"}},{d-0.38:.3f});""")
CAP_ON.append((t_con, 27.63))

# ================= 6 FILA (P&B) =================
a, d = add("fila", 28.0, 32.25)
L = lambda t: t - a
t_para, t_est, t_anos = wt("Para", after=27.5), wt("está"), wt("anos")
scene("fila", f"""    <div id="bT" class="ab" style="left:0;top:0;width:1080px;height:130px;background:#000"></div>
    <div id="bB" class="ab" style="left:0;top:1790px;width:1080px;height:130px;background:#000"></div>
    <div class="c it" id="f1" style="top:300px;font-size:50px;color:{CREAM};text-shadow:0 4px 18px rgba(0,0,0,.7)">Para quem ganhou na Justiça</div>
    <div class="c it" id="f2" style="top:366px;font-size:50px;color:{CREAM};text-shadow:0 4px 18px rgba(0,0,0,.7)">e está cansado de esperar</div>
    <div class="c it" id="f3" style="top:440px;font-size:112px;font-weight:700;color:#FFFFFF;text-shadow:0 6px 28px rgba(0,0,0,.75)">anos na fila.</div>""",
 f"""    tl.fromTo("#bT",{{y:-130}},{{y:0,duration:.8,ease:"expo.out"}},0);
    tl.fromTo("#bB",{{y:130}},{{y:0,duration:.8,ease:"expo.out"}},0);
    tl.fromTo("#f1",{{opacity:0,y:10,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:1.0,ease:"power2.out"}},{max(.1,L(t_para)):.3f});
    tl.fromTo("#f2",{{opacity:0,y:10,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:1.0,ease:"power2.out"}},{L(t_est):.3f});
    tl.fromTo("#f3",{{opacity:0,y:20,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:1.1,ease:"power2.out"}},{L(t_anos)-0.6:.3f});
    tl.to("#bT",{{y:-130,duration:.4,ease:"power3.in"}},{d-0.4:.3f});
    tl.to("#bB",{{y:130,duration:.4,ease:"power3.in"}},{d-0.4:.3f});
    tl.to("#f1,#f2,#f3",{{opacity:0,duration:.25,ease:"power2.in"}},{d-0.27:.3f});""")

# ================= 7 CONFIANÇA =================
a, d = add("conf", 32.25, 36.45)
L = lambda t: t - a
t_mais, t_conf, t_par2, t_ant2, t_cal = wt("mais", after=32), wt("confiança"), wt("para", after=33), wt("antecipação"), wt("calma")
fsK = fit("CONFIANÇA", 900, 170, 800)
scene("conf", f"""    <div class="c lab" style="top:290px">{W("MAIS", "k1")}</div>
    <div class="c H" style="top:344px;font-size:{fsK}px">{W("*CONFIANÇA*", "kh", True)}</div>
    <div class="c lab" style="top:{344+fsK+26}px;font-size:30px">{W("PARA AVALIAR A ANTECIPAÇÃO", "kq")}</div>
    <div class="c it" id="k-cal" style="top:{344+fsK+80}px;font-size:84px;font-weight:700;color:{GOLD};text-shadow:0 6px 26px rgba(0,0,0,.6)">com calma</div>""",
 f"""    tl.set(".k1,.kq,#k-cal",{{opacity:0}},0);
{fade('.k1-0', max(.05, L(t_mais)-0.1), .5, 8)}{rise('.kh', L(t_conf)-0.2)}{lab_words('kq', 4, [L(t_par2), L(t_par2)+0.25, L(t_ant2)-0.08, L(t_ant2)+0.05])}{soft('#k-cal', L(t_cal)-0.35, .5)}{out_('#root .w, #k-cal', d-0.3, .28)}""")

# ================= 8 COMPARAR =================
a, d = add("comp", 36.45, 40.0)
L = lambda t: t - a
t_comp, t_bol = wt("comparar"), wt("realmente")
def pcard(i, lab, an, bo, x):
    return f'''<div class="panel pc" id="pc{i}" style="left:{x}px;top:300px;width:440px;height:300px;">
  <div class="lab" style="position:absolute;left:34px;top:32px;font-size:28px;color:{GOLD}">{lab}</div>
  <div class="hair ab" style="left:34px;top:84px;width:372px;opacity:.6"></div>
  <div style="position:absolute;left:34px;top:110px;font:500 28px 'Inter';letter-spacing:.04em;color:rgba(244,237,224,.6)">Valor anunciado</div>
  <div style="position:absolute;left:34px;top:152px;width:372px;height:6px;border-radius:3px;background:rgba(244,237,224,.1)"><div class="bar" style="width:{an}%;height:100%;border-radius:3px;background:rgba(244,237,224,.45)"></div></div>
  <div style="position:absolute;left:34px;top:192px;font:600 28px 'Inter';letter-spacing:.04em;color:{CREAM}">Entra no bolso</div>
  <div style="position:absolute;left:34px;top:238px;width:372px;height:10px;border-radius:5px;background:rgba(244,237,224,.1)"><div class="bar" style="width:{bo}%;height:100%;border-radius:5px;background:{GOLD};box-shadow:0 0 14px rgba(233,185,73,.55)"></div></div>
</div>'''
scene("comp", f"""    {pcard(0, "PROPOSTA A", 92, 48, 70)}{pcard(1, "PROPOSTA B", 78, 72, 570)}
    <div class="c lab" id="p-il" style="top:626px;font-size:28px;color:rgba(244,237,224,.6)">EXEMPLO ILUSTRATIVO</div>""",
 f"""    tl.fromTo("#pc0",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.8,ease:"expo.out"}},{max(.05,L(t_comp)-0.1):.3f});
    tl.fromTo("#pc1",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.8,ease:"expo.out"}},{max(.05,L(t_comp)+0.06):.3f});
    tl.fromTo(".bar",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:.9,ease:"power3.out",stagger:.1}},{L(t_comp)+0.4:.3f});
{fade('#p-il', L(t_comp)+0.7, .5, 6)}    tl.to("#pc1",{{borderColor:"rgba(233,185,73,1)",boxShadow:"0 0 50px rgba(233,185,73,.35)",duration:.6,ease:"power2.out"}},{L(t_bol):.3f});
    tl.to("#pc0",{{opacity:.45,duration:.6,ease:"power2.out"}},{L(t_bol):.3f});
{out_('.pc,#p-il', d-0.38)}""")
CAP_ON.append((t_comp, 39.8))

# ================= 9 PERGUNTA (texto atrás) =================
a, d = add("perg", 40.0, 43.0)
L = lambda t: t - a
t_seu, t_vir, t_prec2, t_ou = wt("seu"), wt("virou"), wt("precatório", after=40), wt("ou")
fsP = fit("PRECATÓRIO?", 930, 250, 800)
topP = 655 - int(fsP * 0.86)
scene("perg", f"""    <div class="c lab" style="top:{topP-64}px">{W("O SEU JÁ VIROU", "p1")}</div>
    <div class="c H" style="top:{topP}px;font-size:{fsP}px;filter:drop-shadow(0 10px 30px rgba(0,0,0,.5))">{W("*PRECATÓRIO?*", "p2", True)}</div>
    <div class="c" style="top:{CAP_Y}px"><span class="pill" id="p-ou">OU AINDA NÃO?</span></div>""",
 f"""    tl.set(".p1",{{opacity:0}},0);
{lab_words('p1', 4, [L(t_seu)-0.1, L(t_seu), L(t_vir)-0.12, L(t_vir)])}{rise('.p2', L(t_prec2)-0.2, .85)}{soft('#p-ou', L(t_ou)-0.12)}    tl.to(".p2",{{yPercent:105,duration:.45,ease:"power3.in"}},{d-0.5:.3f});
{out_('.p1,#p-ou', d-0.3, .25)}""")

# ================= 10 RESPONDE =================
a, d = add("resp", 43.0, 45.6)
L = lambda t: t - a
t_resp, t_exp = wt("Responde"), wt("explico")
ico = f'<svg width="34" height="34" viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z" fill="none" stroke="{GOLD}" stroke-width="1.8" stroke-linejoin="round"/></svg>'
scene("resp", f"""    <div class="c lab" style="top:300px">{W("EU TE EXPLICO", "r1")}</div>
    <div class="c H" style="top:356px;font-size:{fit('O PRÓXIMO PASSO', 900, 110, 800)}px">{W("O *PRÓXIMO* *PASSO*", "r2", True)}</div>
    <div class="c" style="top:{CAP_Y}px"><span class="pill" id="r-b">{ico}RESPONDE AQUI</span></div>""",
 f"""    gsap.set("#r-b",{{opacity:0}});
{soft('#r-b', max(0.05, L(t_resp)))}    tl.set(".r1",{{opacity:0}},0);
{lab_words('r1', 3, [L(t_exp)-0.35, L(t_exp)-0.2, L(t_exp)])}{rise('.r2', L(t_exp)+0.2)}{out_('#root .w, #r-b', d-0.3, .25)}""")

# ================= 11 FINAL =================
a, d = add("final", 45.6, DUR)
igk = f'<svg width="46" height="46" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="{INK}" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="{INK}" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.2" fill="{INK}"/></svg>'
wa = f'<svg width="52" height="52" viewBox="0 0 24 24"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-linejoin="round"/><path d="M9 8.5c0 3.6 2.9 6.5 6.5 6.5l1-1.6-2-1-1 .9a5 5 0 0 1-2.8-2.8l.9-1-1-2z" fill="{GOLD}"/></svg>'
scene("final", f"""    <div id="f-bg" class="ab" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(110% 75% at 50% 36%,#241B10 0%,#110D08 55%,#060403 100%);"></div>
    <div id="f-cam" class="ab" style="left:0;top:0;width:1080px;height:1920px">
      <div class="c" style="top:360px;height:240px">
        <div style="position:relative;width:240px;height:240px;margin:0 auto">
          <svg id="f-ring" width="240" height="240" viewBox="0 0 240 240" style="position:absolute;inset:0;overflow:visible"><circle cx="120" cy="120" r="116" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="728.8" stroke-dashoffset="728.8" transform="rotate(-90 120 120)"/></svg>
          <div id="f-pic" style="position:absolute;left:18px;top:18px;width:204px;height:204px;border-radius:50%;background:radial-gradient(circle at 50% 35%,#2A2115,#100C07);display:flex;align-items:center;justify-content:center;"><svg width="104" height="104" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="{GOLD}" stroke-width="1.5"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="{GOLD}" stroke-width="1.5"/><circle cx="17.4" cy="6.6" r="1.1" fill="{GOLD}"/></svg></div>
        </div>
      </div>
      <div class="c H" style="top:650px;font-size:{fit('@viniciuscaesar_',860,84,800)}px;color:{CREAM}">{W("@viniciuscaesar_","fh",True)}</div>
      <div class="c lab" id="f-sub" style="top:756px;font-size:28px;color:rgba(244,237,224,.75)">COMPRA E VENDA DE PRECATÓRIOS</div>
      <div class="c" style="top:822px"><div id="f-div" style="width:480px;height:1.5px;margin:0 auto;background:linear-gradient(90deg,transparent,{GOLD},transparent)"></div></div>
      <div class="c" style="top:862px">
        <div id="f-btn" style="position:relative;display:inline-flex;align-items:center;justify-content:center;width:700px;height:108px;border-radius:999px;background:linear-gradient(180deg,#F3D27E,{GOLD} 60%,#D29E2E);box-shadow:0 16px 40px rgba(0,0,0,.4);">
          <div id="f-b1" style="position:absolute;display:flex;align-items:center;gap:16px;white-space:nowrap;font:700 36px 'Inter';letter-spacing:.12em;color:{INK}">{igk}SEGUIR NO INSTAGRAM</div>
          <div id="f-b2" style="position:absolute;display:flex;align-items:center;gap:16px;white-space:nowrap;font:700 38px 'Inter';letter-spacing:.16em;color:{INK};opacity:0"><svg width="40" height="40" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>SEGUINDO</div>
        </div>
      </div>
      <div class="c" style="top:1010px">
        <div id="f-wa" style="display:inline-flex;align-items:center;gap:22px;padding:22px 40px;border-radius:26px;border:1.5px solid rgba(233,185,73,.5);background:rgba(244,237,224,.04)">
          {wa}<div style="text-align:left"><div style="font:600 28px 'Inter';letter-spacing:.18em;color:rgba(244,237,224,.7)">FALE COMIGO NO WHATSAPP</div><div style="font:700 50px 'Inter';letter-spacing:.02em;color:{CREAM}">(82) 99129-4358</div></div>
        </div>
      </div>
      <div class="c lab" id="f-end" style="top:1180px;font-size:28px;color:rgba(244,237,224,.7)">SIGA PARA ACOMPANHAR AS NOVIDADES</div>
    </div>""",
 f"""    tl.fromTo("#f-bg",{{clipPath:"circle(0% at 50% 50%)"}},{{clipPath:"circle(150% at 50% 50%)",duration:.9,ease:"power3.inOut"}},0);
    tl.fromTo("#f-cam",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.9,ease:"expo.out"}},0.35);
    tl.fromTo("#f-pic",{{opacity:0,scale:.9}},{{opacity:1,scale:1,duration:.8,ease:"expo.out"}},0.45);
    tl.fromTo("#f-ring circle",{{strokeDashoffset:728.8}},{{strokeDashoffset:0,duration:1.3,ease:"power2.inOut"}},0.5);
{rise('.fh', 0.8, .9)}{fade('#f-sub', 1.05, .6, 8)}    tl.fromTo("#f-div",{{scaleX:0}},{{scaleX:1,duration:.8,ease:"power3.inOut"}},1.2);
{fade('#f-btn', 1.4, .7, 20)}{fade('#f-wa', 1.75, .7, 20)}    tl.to("#f-btn",{{scale:.97,duration:.12,ease:"power2.in"}},2.35);
    tl.to("#f-btn",{{scale:1,duration:.4,ease:"power3.out"}},2.47);
    tl.to("#f-b1",{{opacity:0,y:-14,duration:.2}},2.45);
    tl.fromTo("#f-b2",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.4,ease:"expo.out"}},2.52);
    tl.to("#f-btn",{{background:"linear-gradient(180deg,#F7F1E5,#EDE3CF 60%,#E2D4B8)",duration:.3}},2.45);
{fade('#f-end', 2.6, .7, 10)}""")

# ================= LEGENDAS =================
groups, cur = [], []
for x in WORDS:
    if not any(s - 0.05 <= x["s"] < e for s, e in CAP_ON):
        if cur: groups.append(cur); cur = []
        continue
    cur.append(x)
    if len(cur) >= 3 or x["w"][-1] in ",.?" or (len(cur) >= 2 and len("".join(c["w"] for c in cur)) > 15):
        groups.append(cur); cur = []
if cur: groups.append(cur)
KEY = {"vigor", "705", "cnj", "cessão", "brasil", "inteiro", "tabelião", "acordo", "direto", "vigente", "conta", "titular", "comparar", "propostas", "bolso", "valor"}
cap_html, cap_js = "", ""
for gi, g in enumerate(groups):
    spans = ""
    for wi, x in enumerate(g):
        k = re.sub(r"[^\wÀ-ú]", "", x["w"]).lower() in KEY
        spans += f'<span class="cw g{gi}w{wi}" style="{f"color:{GOLD};" if k else ""}">{esc(x["w"].upper())}</span> '
    cap_html += f'    <div class="cg" id="g{gi}">{spans.strip()}</div>\n'
    s = g[0]["s"]; e = min(g[-1]["e"] + 0.15, groups[gi + 1][0]["s"] - 0.02) if gi + 1 < len(groups) else g[-1]["e"] + 0.2
    cap_js += f'    tl.fromTo("#g{gi}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.22,ease:"power3.out"}},{s:.3f});\n'
    for wi, x in enumerate(g):
        cap_js += f'    tl.fromTo(".g{gi}w{wi}",{{opacity:.45}},{{opacity:1,duration:.1}},{x["s"]:.3f});\n'
    cap_js += f'    tl.to("#g{gi}",{{opacity:0,duration:.12}},{e:.3f});\n'
scene("captions", cap_html, "    gsap.set('.cg',{opacity:0});\n" + cap_js,
      f".cg{{position:absolute;left:130px;right:130px;top:{CAP_Y}px;text-align:center;font-family:'MontserratV';font-weight:800;font-size:54px;letter-spacing:.005em;line-height:1.12;color:{CREAM};text-shadow:0 2px 0 rgba(0,0,0,.3),0 4px 20px rgba(0,0,0,.8);}}")

# ================= ÍNDICE =================
hosts = "\n".join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:5"></div>' for c, a, b in S)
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
      #leak{{position:absolute;left:-900px;top:-200px;width:900px;height:2400px;background:linear-gradient(90deg,transparent,rgba(255,200,90,.22),rgba(255,236,200,.3),rgba(255,200,90,.22),transparent);}}
      #dim{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.5) 0%,rgba(0,0,0,0) 36%,rgba(0,0,0,0) 62%,rgba(0,0,0,.45) 100%);}}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
      <div id="dim" data-layout-ignore style="z-index:1"></div>
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="45.6" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:4"></div>
      <div id="leak" data-layout-ignore style="z-index:8"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#leak",{{x:0,rotation:14}},0);
      tl.fromTo("#leak",{{x:0}},{{x:2900,duration:1.0,ease:"power2.inOut",immediateRender:false}},10.5);
      tl.fromTo("#leak",{{x:0}},{{x:2900,duration:1.0,ease:"power2.inOut",immediateRender:false}},31.85);
      tl.fromTo("#leak",{{x:0}},{{x:2900,duration:1.0,ease:"power2.inOut",immediateRender:false}},36.1);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{P}/index.html", "w").write(idx)
print("cenas", len(S), "grupos", len(groups))
