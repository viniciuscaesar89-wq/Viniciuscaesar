import sys, os, json, html, random, re
from PIL import ImageFont
P, HANDS = sys.argv[1], sys.argv[2]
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

# ---------------- mãos ----------------
HF = json.load(open(HANDS))["frames"]
def track(a, b, side, pt=8, maxjump=260, keep=None):
    """trajetória suavizada (px) de um dedo/palma entre a e b (tempo de saída)."""
    raw = []
    last = None
    for f in range(int(a * 30), int(b * 30) + 1):
        cand = [h for h in HF[f] if side is None or h["side"][0] == side] if f < len(HF) else []
        best = None
        for h in cand:
            x, y = h["pts"][pt][0] * 1080, h["pts"][pt][1] * 1920
            if keep and not keep(x, y): continue
            if last and ((x - last[0]) ** 2 + (y - last[1]) ** 2) ** .5 > maxjump: continue
            if best is None or (last and ((x-last[0])**2+(y-last[1])**2) < ((best[0]-last[0])**2+(best[1]-last[1])**2)): best = (x, y)
        raw.append(best)
        if best: last = best
    # preencher buracos
    idx = [i for i, v in enumerate(raw) if v]
    if not idx: return []
    out = []
    for i in range(len(raw)):
        if raw[i]: out.append(raw[i]); continue
        p = max([j for j in idx if j < i], default=None); n = min([j for j in idx if j > i], default=None)
        if p is None: out.append(raw[n])
        elif n is None or n - p > 24: out.append(raw[p])
        else:
            u = (i - p) / (n - p); out.append((raw[p][0] + (raw[n][0] - raw[p][0]) * u, raw[p][1] + (raw[n][1] - raw[p][1]) * u))
    # suavização ida e volta
    for rng in (range(1, len(out)), range(len(out) - 2, -1, -1)):
        prev = None
        for i in rng:
            j = i - 1 if rng.step == 1 else i + 1
            out[i] = (out[j][0] * .55 + out[i][0] * .45, out[j][1] * .55 + out[i][1] * .45)
    return [(round(int(a * 30) / 30 + k / 30, 4), round(x, 1), round(y, 1)) for k, (x, y) in enumerate(out)]
def at(tr, t):
    return min(tr, key=lambda p: abs(p[0] - t))

def js_track(sel, tr, t0, dx=0, dy=0, clampy=None, clampx=(60, 1020)):
    pts = []
    for t, x, y in tr:
        x += dx; y += dy
        if clampy: y = max(clampy[0], min(clampy[1], y))
        x = max(clampx[0], min(clampx[1], x))
        pts.append(f"[{t - t0:.3f},{x:.0f},{y:.0f}]")
    return f'    [{",".join(pts)}].forEach(p=>tl.set("{sel}",{{x:p[1],y:p[2]}},p[0]));\n'

# ---------------- base de estilo ----------------
BASE_CSS = f"""
@font-face{{font-family:'MontserratV';src:url('assets/fonts/Montserrat.ttf');font-weight:100 900;}}
@font-face{{font-family:'PlayfairV';src:url('assets/fonts/PlayfairDisplay-Italic.ttf');font-weight:400 900;font-style:italic;}}
#root{{position:absolute;inset:0;font-family:'Inter',sans-serif;color:#fff;}}
.c{{position:absolute;left:0;right:0;text-align:center;}}
.q{{font:800 46px 'Inter';letter-spacing:.05em;color:{CREAM};text-shadow:0 4px 18px rgba(0,0,0,.7);white-space:nowrap;}}
.H{{font-family:'MontserratV';font-weight:900;letter-spacing:-.02em;line-height:1;white-space:nowrap;}}
.w{{display:inline-block;}}
.m{{display:inline-block;overflow:hidden;vertical-align:top;padding:0 .04em .06em;margin:0 -.04em -.06em;}}
.acc{{background:linear-gradient(180deg,#FFE58A 0%,#F7BE12 52%,#D98A00 100%);-webkit-background-clip:text;background-clip:text;color:transparent;}}
.chip{{display:inline-flex;align-items:center;gap:12px;padding:12px 28px;border-radius:999px;background:{GOLD};color:{INK};font:900 34px 'Inter';letter-spacing:.08em;white-space:nowrap;box-shadow:0 12px 34px rgba(0,0,0,.45);}}
.glass{{position:absolute;color:{INK};background:linear-gradient(165deg,rgba(252,248,240,.97),rgba(243,233,214,.95));border:2px solid rgba(214,163,30,.75);border-radius:34px;box-shadow:0 24px 60px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.9);}}
.mono{{font:700 28px 'Courier New',monospace;letter-spacing:.14em;color:{GOLD};white-space:nowrap;}}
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
def blur_in(sel, t, d=.32): return f'    tl.fromTo("{sel}",{{opacity:0,filter:"blur(12px)",y:14}},{{opacity:1,filter:"blur(0px)",y:0,duration:{d},ease:"power3.out"}},{t:.3f});\n'
def rise(sel, t, d=.6, st=.06): return f'    tl.fromTo("{sel}",{{yPercent:112}},{{yPercent:0,duration:{d},ease:"expo.out",stagger:{st}}},{t:.3f});\n'
def pop(sel, t): return f'    tl.fromTo("{sel}",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2.2)"}},{t:.3f});\n'
def out_(sel, t, d=.25): return f'    tl.to("{sel}",{{opacity:0,filter:"blur(10px)",duration:{d},ease:"power2.in"}},{t:.3f});\n'
def words_in(cls, n, t_list):
    return "".join(blur_in(f".{cls}-{i}", t) for i, t in zip(range(n), t_list))

S = []
def add(cid, a, b): S.append((cid, a, b)); return a, b - a
CAP_ON = []  # faixas com legenda

# ================= 1 GANCHO =================
a, d = add("hook", 0, 3.95)
fsB = fit("SEGURO", 930, 330)
topB = 700 - int(fsB * 0.86)
t_ant, t_pre, t_fic, t_mai, t_seg, t_apa = [wt(x) for x in ("Antecipar", "precatório", "ficou", "mais", "seguro", "partir")]
scene("hook", f"""    <div class="c q" style="top:286px;font-size:50px">{W("ANTECIPAR PRECATÓRIO", "h1")}</div>
    <div class="c q" style="top:352px;font-size:50px">{W("FICOU MAIS", "h2")}</div>
    <div class="c H" style="top:{topB}px;font-size:{fsB}px;filter:drop-shadow(0 10px 30px rgba(0,0,0,.55))">{W("SEGURO", "hb", True, True)}</div>
    <div class="c H" id="hgl" style="top:{topB}px;font-size:{fsB}px;color:transparent;background:linear-gradient(100deg,transparent 40%,rgba(255,255,255,.85) 50%,transparent 60%);background-size:300% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;">SEGURO</div>
    <div class="c" style="top:1150px"><span class="chip" id="hchip">A PARTIR DE HOJE</span></div>""",
 f"""    tl.set(".h1,.h2",{{opacity:0}},0);
{blur_in('.h1-0', max(0.05, t_ant-0.1))}{blur_in('.h1-1', t_pre)}{blur_in('.h2-0', t_fic)}{blur_in('.h2-1', t_mai)}    tl.fromTo(".hb",{{yPercent:112}},{{yPercent:0,duration:.75,ease:"expo.out"}},0.0);
    tl.fromTo(".hb",{{scale:1}},{{scale:1.06,duration:.18,yoyo:true,repeat:1,ease:"power2.out"}},{t_seg:.3f});
    tl.fromTo("#hgl",{{backgroundPosition:"100% 0"}},{{backgroundPosition:"0% 0",duration:.9,ease:"power2.inOut"}},{t_seg-0.1:.3f});
{pop('#hchip', t_apa-0.15)}    tl.to(".hb",{{yPercent:112,duration:.4,ease:"power3.in"}},{d-0.45:.3f});
{out_('.h1,.h2,#hchip,#hgl', d-0.3)}""")

# ================= 2 EM VIGOR / 705 =================
a, d = add("vigor", 3.95, 10.8)
L = lambda t: t - a
t_ent, t_res, t_705, t_bra = wt("Entrou"), wt("Resolução"), wt("705"), wt("Brasil")
fs7 = fit("705", 760, 430)
top7 = 712 - int(fs7 * 0.86)
digits = "705"
roll = ""
for i, dg in enumerate(digits):
    seq = "".join(f"<div>{k}</div>" for k in list(range(10)) + [int(dg)])
    roll += f'<span class="m" style="height:{fs7}px;line-height:1"><span class="w r{i}" style="display:block">{seq.replace("<div>", f"<div class=acc style=height:{fs7}px>")}</span></span>'
rings = "".join(f'<div class="ring ab" style="left:540px;top:790px;width:20px;height:20px;border:4px solid rgba(245,183,0,.85);border-radius:50%;"></div>' for _ in range(4))
scene("vigor", f"""    <div class="c q" id="v-ent" style="top:262px;font-size:38px;letter-spacing:.3em">ENTROU</div>
    <div class="c" style="top:322px"><div id="v-st" style="display:inline-block;padding:14px 40px;border:6px solid {GOLD};border-radius:18px;color:{GOLD};font-family:'MontserratV';font-weight:900;font-size:110px;letter-spacing:.02em;line-height:1;box-shadow:inset 0 0 0 4px rgba(0,0,0,.25),0 0 40px rgba(245,183,0,.35);text-shadow:0 0 30px rgba(245,183,0,.4)">EM VIGOR</div></div>
    <div class="c q" id="v-res" style="top:330px;font-size:44px">{W("RESOLUÇÃO CNJ Nº", "vr")}</div>
    <div id="v-band" class="ab" style="left:0;top:250px;width:1080px;height:760px;overflow:hidden">{rings.replace("top:790px","top:540px")}</div>
    <div class="c H" style="top:{top7}px;font-size:{fs7}px;filter:drop-shadow(0 12px 34px rgba(0,0,0,.6))">{roll}</div>""",
 f"""    tl.set("#v-res,.vr",{{opacity:0}},0);
    tl.fromTo("#v-ent",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.5,ease:"expo.out"}},{max(0.05,L(t_ent)-0.05):.3f});
    tl.fromTo("#v-st",{{opacity:0,scale:2.4,rotation:-14}},{{opacity:1,scale:1,rotation:-5,duration:.2,ease:"power4.in"}},{L(t_ent)+0.25:.3f});
    tl.fromTo("#v-st",{{x:0}},{{x:12,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(t_ent)+0.45:.3f});
    tl.to("#v-st",{{scale:.4,x:0,y:-88,rotation:0,duration:.55,ease:"expo.inOut"}},{L(t_res)-0.35:.3f});
    tl.to("#v-ent",{{opacity:0,duration:.2}},{L(t_res)-0.35:.3f});
    tl.set("#v-res",{{opacity:1}},{L(t_res)-0.1:.3f});
{words_in('vr', 3, [L(t_res)-0.05, L(t_705)-0.45, L(t_705)-0.25])}""" + "".join(
 f'    tl.fromTo(".r{i}",{{y:0}},{{y:-{fs7*10},duration:{0.9+i*0.18:.2f},ease:"power3.out"}},{L(t_705)-0.35:.3f});\n' for i in range(3)) +
 f"""    tl.fromTo(".r0,.r1,.r2",{{opacity:0}},{{opacity:1,duration:.15}},{L(t_705)-0.35:.3f});
    tl.set(".r0,.r1,.r2",{{opacity:0}},0);
    tl.set(".ring",{{xPercent:-50,yPercent:-50,opacity:0}},0);
    tl.fromTo(".ring",{{width:20,height:20,opacity:.9}},{{width:1500,height:1500,opacity:0,duration:1.8,ease:"power2.out",stagger:.32}},{L(t_bra)-0.15:.3f});
    tl.to(".r0,.r1,.r2",{{yPercent:30,opacity:0,duration:.4,ease:"power3.in"}},{d-0.45:.3f});
{out_('#v-res,#v-st', d-0.35)}""")
CAP_ON.append((t_ent, 10.56))

# ================= 3 QUADRO ECONÔMICO (mão) =================
a, d = add("quadro", 10.8, 18.5)
L = lambda t: t - a
low = lambda x, y: y > 1250
trR = track(10.9, 18.4, "R", 8, keep=low)
trAny = track(14.9, 15.5, None, 8)  # mão levantada no "deságio"
t_tem, t_bem, t_val, t_des, t_cus, t_liq = wt("tem"), wt("bem"), wt("valor"), wt("deságio"), wt("custos"), wt("recebe")
rows = [("VALOR DO CRÉDITO", t_val), ("DESÁGIO", t_des), ("CUSTOS", t_cus), ("VOCÊ RECEBE LÍQUIDO", wt("quanto"))]
rowy = [438, 498, 558, 622]
rhtml = ""
for i, (lab, _) in enumerate(rows):
    last = i == 3
    rhtml += f'''<div class="row ab" id="qr{i}" style="left:{110 if not last else 96}px;top:{rowy[i]}px;width:{860 if not last else 888}px;height:{54 if not last else 66}px;border-radius:14px;{'background:linear-gradient(90deg,#F5B700,#FFD45A);' if last else ''}display:flex;align-items:center;justify-content:space-between;padding:0 22px;">
      <div style="display:flex;align-items:center;gap:14px"><svg width="34" height="34" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="{INK if last else '#C88F00'}"/><path d="M6.5 12.5l3.6 3.6 7.4-7.6" fill="none" stroke="#FFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
      <span style="font:900 {34 if last else 31}px 'Inter';letter-spacing:.03em;color:{INK};white-space:nowrap">{lab}</span></div>
      <div style="width:{150 if not last else 190}px;height:14px;border-radius:7px;background:{'rgba(42,34,22,.85)' if last else 'rgba(42,34,22,.18)'}"></div></div>'''
fly = "".join(f'<div class="fly ab" id="qf{i}"><span class="chip" style="font-size:30px;padding:10px 22px">{lab}</span></div>' for i, (lab, _) in enumerate(rows))
scene("quadro", f"""    <div id="q-ret" class="ab"><svg width="120" height="120" viewBox="0 0 120 120" style="position:absolute;left:-60px;top:-60px;overflow:visible">
      <circle cx="60" cy="60" r="34" fill="none" stroke="{GOLD}" stroke-width="4"/><circle cx="60" cy="60" r="6" fill="{GOLD}"/>
      <path d="M60 8v18M60 94v18M8 60h18M94 60h18" stroke="{GOLD}" stroke-width="4" stroke-linecap="round"/></svg>
      <div class="mono" style="position:absolute;left:52px;top:-74px">● MÃO · RASTREADA</div></div>
    <div class="glass" id="q-card" style="left:70px;top:282px;width:940px;height:428px;">
      <div style="position:absolute;left:44px;top:34px;font-family:'MontserratV';font-weight:900;font-size:50px;letter-spacing:-.01em;color:{INK};white-space:nowrap">QUADRO ECONÔMICO</div>
      <div id="q-bem" style="position:absolute;right:34px;top:36px"><span class="chip" style="font-size:28px;padding:8px 18px;background:{INK};color:{GOLD}">BEM CLARO</span></div>
      <div style="position:absolute;left:44px;right:44px;top:122px;height:2px;background:linear-gradient(90deg,{GOLD},transparent)"></div>
    </div>
    <div id="q-rows" class="ab" style="left:0;top:0">{rhtml}</div>
    {fly}""",
 js_track("#q-ret", trR, a, clampy=(1240, 1820)) +
 f"""    tl.set("#q-ret",{{opacity:0}},0);
    tl.fromTo("#q-ret",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.35,ease:"expo.out"}},0.15);
    tl.to("#q-ret",{{opacity:0,duration:.3}},{L(t_val)-0.2:.3f});
    tl.fromTo("#q-card",{{opacity:0,rotationX:-80,transformOrigin:"50% 0%",transformPerspective:1200}},{{opacity:1,rotationX:0,duration:.8,ease:"expo.out"}},{L(t_tem)-0.1:.3f});
{pop('#q-bem', L(t_bem))}    tl.set(".row",{{opacity:0}},0);
""" + "".join(
 (lambda i, lab, t: (lambda sx, sy: f"""    tl.set("#qf{i}",{{xPercent:-50,yPercent:-50,x:{sx:.0f},y:{sy:.0f},opacity:0,scale:.4}},0);
    tl.to("#qf{i}",{{opacity:1,scale:1,duration:.22,ease:"back.out(2)"}},{L(t)-0.05:.3f});
    tl.to("#qf{i}",{{x:540,y:{rowy[i]+30},scale:.8,duration:.45,ease:"expo.inOut"}},{L(t)+0.15:.3f});
    tl.to("#qf{i}",{{opacity:0,duration:.1}},{L(t)+0.58:.3f});
    tl.fromTo("#qr{i}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.3,ease:"expo.out"}},{L(t)+0.55:.3f});
""")(*( (at(trAny, t)[1], max(1050, at(trAny, t)[2]-60)) if (i == 1 and trAny) else (max(200, min(880, at(trR, t)[1])), max(1250, min(1520, at(trR, t)[2]-60))) )))(i, lab, t)
 for i, (lab, t) in enumerate(rows)) +
 f"""    tl.fromTo("#qr3",{{boxShadow:"0 0 0 rgba(245,183,0,0)"}},{{boxShadow:"0 0 46px rgba(245,183,0,.85)",duration:.25,yoyo:true,repeat:3}},{L(wt("quanto"))+0.7:.3f});
    tl.to("#q-card,#q-rows",{{y:-60,opacity:0,filter:"blur(10px)",duration:.28,ease:"power3.in"}},{d-0.3:.3f});""")

# ================= 4 ANTES DE ASSINAR =================
a, d = add("assinar", 18.5, 20.3)
L = lambda t: t - a
t_ass, t_qq = wt("assinar"), wt("qualquer")
fsA = fit("ASSINAR", 900, 170)
sig = "M40 120 C 70 40, 110 40, 120 100 S 150 160, 180 90 C 200 40, 230 60, 225 110 C 222 150, 260 140, 290 80 C 305 50, 330 60, 335 100 C 340 130, 380 120, 420 70 L 470 60"
scene("assinar", f"""    <div class="c q" style="top:282px">{W("ANTES DE", "a1")}</div>
    <div class="c H" style="top:346px;font-size:{fsA}px">{W("*ASSINAR*", "a2", True)}</div>
    <div class="ab" id="a-sig" style="left:290px;top:1250px;width:520px;height:200px">
      <svg width="520" height="200" viewBox="0 0 520 200" style="overflow:visible"><path id="a-path" d="{sig}" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1400" stroke-dashoffset="1400"/>
      <line x1="20" y1="168" x2="500" y2="168" stroke="rgba(247,240,227,.7)" stroke-width="3" stroke-dasharray="10 10"/></svg>
      <div class="mono" style="position:absolute;left:20px;top:180px;color:{CREAM};font-size:30px">ASSINATURA</div></div>""",
 f"""    tl.set(".a1",{{opacity:0}},0);
{words_in('a1', 2, [0.06, 0.18])}{rise('.a2', max(0.1, L(t_ass)-0.2))}    tl.fromTo("#a-sig",{{opacity:0}},{{opacity:1,duration:.2}},0.2);
    tl.fromTo("#a-path",{{strokeDashoffset:1400}},{{strokeDashoffset:0,duration:1.1,ease:"power1.inOut"}},0.3);
{out_('#root .w, #a-sig', d-0.25)}""")
CAP_ON.append((t_qq - 0.02, 20.0))

# ================= 5 CHECKLIST (tabelião, acordo, conta) =================
a, d = add("check", 20.3, 28.0)
L = lambda t: t - a
t_con, t_tab, t_ver, t_vig, t_pag, t_tit = wt("conferência"), wt("tabelião"), wt("verificação"), wt("vigente"), wt("pagamento"), wt("titular")
trL = track(22.5, 24.15, "L", 9, maxjump=300)
trR2 = track(22.5, 24.15, "R", 9, maxjump=300)
trC = track(25.4, 27.65, "R", 8, keep=lambda x, y: y > 1300)
items = [("CONFERÊNCIA DO TABELIÃO", t_con, t_tab + 0.35), ("VERIFICAÇÃO DE ACORDO DIRETO VIGENTE", t_ver, t_vig + 0.45), ("PAGAMENTO NA CONTA DO TITULAR", t_pag, t_tit + 0.45)]
iy = [400, 478, 556]
ih = ""
for i, (lab, _, _) in enumerate(items):
    ih += f'''<div class="it ab" id="ci{i}" style="left:112px;top:{iy[i]}px;width:856px;height:62px;display:flex;align-items:center;gap:18px">
      <div style="position:relative;width:46px;height:46px;flex:none"><div style="position:absolute;inset:0;border-radius:12px;border:3px solid #C88F00"></div>
      <svg class="ck" id="ck{i}" width="46" height="46" viewBox="0 0 24 24" style="position:absolute;inset:0"><rect x="1" y="1" width="22" height="22" rx="6" fill="#C88F00"/><path d="M6 12.5l4 4 8-8.5" fill="none" stroke="#FFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
      <span style="font:900 {32 if i != 1 else 29}px 'Inter';letter-spacing:.02em;color:{INK};white-space:nowrap">{lab}</span></div>'''
scene("check", f"""    <div class="glass" id="c-card" style="left:70px;top:282px;width:940px;height:368px;">
      <div style="position:absolute;left:44px;top:30px;display:flex;align-items:center;gap:16px"><span class="chip" style="font-size:28px;padding:8px 18px">705/2026</span><span style="font:900 40px 'Inter';letter-spacing:.04em;color:{INK}">TAMBÉM TEM</span></div>
    </div>
    <div class="ab">{ih}</div>
    <div id="c-scan" class="ab" style="left:0;top:0;width:1080px;height:1920px">
      <svg width="1080" height="1920" style="position:absolute;left:0;top:0;overflow:visible"><line id="c-line" x1="0" y1="0" x2="0" y2="0" stroke="{GOLD}" stroke-width="5" stroke-linecap="round" style="filter:drop-shadow(0 0 10px rgba(245,183,0,.95))"/></svg>
      <div id="c-dL" class="ab" style="width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:{GOLD};box-shadow:0 0 24px {GOLD}"></div>
      <div id="c-dR" class="ab" style="width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:{GOLD};box-shadow:0 0 24px {GOLD}"></div>
      <div id="c-lab" class="ab mono" style="font-size:28px;color:{CREAM};text-shadow:0 2px 10px #000">VERIFICANDO <span id="c-pct">ACORDO DIRETO</span></div>
    </div>
    <div id="c-coin" class="ab"><div style="position:absolute;left:-66px;top:-66px;width:132px;height:132px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#FFF1B8,#F5B700 45%,#B57C00);box-shadow:0 0 40px rgba(245,183,0,.7),inset 0 -6px 0 rgba(0,0,0,.18);display:flex;align-items:center;justify-content:center;font:900 50px 'Inter';color:{INK}">R$</div>
      <div style="position:absolute;left:80px;top:-28px"><span class="chip" style="font-size:28px;padding:8px 18px;background:{CREAM}">NA CONTA DO TITULAR</span></div></div>""",
 f"""    tl.fromTo("#c-card",{{opacity:0,scaleY:0,transformOrigin:"50% 0%"}},{{opacity:1,scaleY:1,duration:.55,ease:"expo.out"}},0.05);
    tl.set(".it,.ck",{{opacity:0}},0);
""" + "".join(f"""    tl.fromTo("#ci{i}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.4,ease:"expo.out"}},{max(0.3, L(s)-0.05):.3f});
    tl.fromTo("#ck{i}",{{opacity:0,scale:2.2,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.5)"}},{L(e):.3f});
""" for i, (_, s, e) in enumerate(items)) +
 # scanner entre as mãos
 "".join((lambda l, r: f'    tl.set("#c-line",{{attr:{{x1:{l[1]:.0f},y1:{l[2]-40:.0f},x2:{r[1]:.0f},y2:{r[2]-40:.0f}}}}},{l[0]-a:.3f});\n    tl.set("#c-dL",{{x:{l[1]:.0f},y:{l[2]-40:.0f}}},{l[0]-a:.3f});\n    tl.set("#c-dR",{{x:{r[1]:.0f},y:{r[2]-40:.0f}}},{l[0]-a:.3f});\n    tl.set("#c-lab",{{x:{max(330,min(750,(l[1]+r[1])/2)):.0f},y:{min(l[2],r[2])-120:.0f}}},{l[0]-a:.3f});\n' )((l[0], max(50, min(1030, l[1])), l[2]), (r[0], max(50, min(1030, r[1])), r[2])) for l, r in zip(trL, trR2)) +
 f"""    tl.set("#c-scan",{{opacity:0}},0);
    tl.set("#c-lab",{{xPercent:-50}},0);
    tl.fromTo("#c-scan",{{opacity:0}},{{opacity:1,duration:.15}},{trL[0][0]-a:.3f});
    tl.fromTo("#c-lab",{{opacity:.35}},{{opacity:1,duration:.12,yoyo:true,repeat:9,ease:"none"}},{trL[0][0]-a:.3f});
    tl.to("#c-scan",{{opacity:0,duration:.2}},{trL[-1][0]-a:.3f});
""" + js_track("#c-coin", trC, a, dy=-190, clampy=(1290, 1480), clampx=(140, 600)) +
 f"""    tl.set("#c-coin",{{opacity:0}},0);
    tl.fromTo("#c-coin",{{opacity:0,scale:.3,rotationY:180}},{{opacity:1,scale:1,rotationY:0,duration:.5,ease:"back.out(1.8)"}},{max(trC[0][0]-a, L(t_pag)):.3f});
    tl.to("#c-coin",{{x:{150},y:{iy[2]+30},scale:.3,opacity:0,duration:.5,ease:"expo.in"}},{trC[-1][0]-a+0.02:.3f});
    tl.to("#c-card,.it",{{opacity:0,y:-40,filter:"blur(8px)",duration:.3,ease:"power3.in"}},{d-0.32:.3f});""")
CAP_ON.append((t_con, 27.63))

# ================= 6 FILA (P&B, calmo) =================
a, d = add("fila", 28.0, 32.25)
L = lambda t: t - a
t_para, t_est, t_anos = wt("Para", after=27.5), wt("está"), wt("anos")
scene("fila", f"""    <div id="bT" class="ab" style="left:0;top:0;width:1080px;height:150px;background:#000"></div>
    <div id="bB" class="ab" style="left:0;top:1770px;width:1080px;height:150px;background:#000"></div>
    <div class="c" id="f1" style="top:300px;font:italic 400 52px 'PlayfairV';color:{CREAM};text-shadow:0 4px 18px rgba(0,0,0,.7)">Para quem ganhou na Justiça</div>
    <div class="c" id="f2" style="top:370px;font:italic 400 52px 'PlayfairV';color:{CREAM};text-shadow:0 4px 18px rgba(0,0,0,.7)">e está cansado de esperar</div>
    <div class="c" id="f3" style="top:440px;font:italic 700 118px 'PlayfairV';color:#FFFFFF;text-shadow:0 6px 28px rgba(0,0,0,.75)">anos na fila.</div>""",
 f"""    tl.fromTo("#bT",{{y:-150}},{{y:0,duration:.6,ease:"expo.out"}},0);
    tl.fromTo("#bB",{{y:150}},{{y:0,duration:.6,ease:"expo.out"}},0);
    tl.fromTo("#f1",{{opacity:0,scale:1.08,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:1.0,ease:"power2.out"}},{max(.1,L(t_para)):.3f});
    tl.fromTo("#f2",{{opacity:0,scale:1.08,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:1.0,ease:"power2.out"}},{L(t_est):.3f});
    tl.fromTo("#f3",{{opacity:0,y:30,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:1.1,ease:"power2.out"}},{L(t_anos)-0.45:.3f});
    tl.to("#bT",{{y:-150,duration:.35,ease:"power3.in"}},{d-0.35:.3f});
    tl.to("#bB",{{y:150,duration:.35,ease:"power3.in"}},{d-0.35:.3f});
{out_('#f1,#f2,#f3', d-0.25, .22)}""")

# ================= 7 CONFIANÇA (entre as mãos) =================
a, d = add("conf", 32.25, 36.45)
L = lambda t: t - a
t_conf, t_par2, t_ant2, t_cal = wt("confiança"), wt("para", after=33), wt("antecipação"), wt("calma")
cL = track(32.1, 33.15, "L", 9, maxjump=300)
cR = track(32.1, 33.15, "R", 9, maxjump=300)
natw = textw("CONFIANÇA", 120)
cjs = ""
for l, r in zip(cL, cR):
    span = abs(l[1] - r[1]) - 60
    sx = max(.45, min(1.6, span / natw))
    cx, cy = (l[1] + r[1]) / 2, (l[2] + r[2]) / 2 - 210
    if l[0] < a: continue
    cjs += f'    tl.set("#k-w",{{x:{cx:.0f},y:{cy:.0f},scaleX:{sx:.3f}}},{l[0]-a:.3f});\n'
fsK = fit("MAIS CONFIANÇA", 960, 120)
scene("conf", f"""    <div id="k-w" class="ab"><div class="H acc" style="position:absolute;left:{-natw/2:.0f}px;top:-60px;font-size:120px;filter:drop-shadow(0 6px 22px rgba(245,183,0,.5))">CONFIANÇA</div></div>
    <div class="c H" id="k-h" style="top:292px;font-size:{fsK}px">{W("MAIS *CONFIANÇA*", "kh", True)}</div>
    <div class="c q" style="top:{292+fsK+20}px">{W("PARA AVALIAR A ANTECIPAÇÃO", "kq")}</div>
    <div class="c" id="k-cal" style="top:{292+fsK+82}px;font:italic 700 96px 'PlayfairV';color:{GOLD};text-shadow:0 6px 26px rgba(0,0,0,.6)">com calma</div>""",
 cjs + f"""    tl.set("#k-w",{{opacity:0}},0);
    tl.fromTo("#k-w",{{opacity:0}},{{opacity:1,duration:.25}},0.1);
    tl.to("#k-w",{{y:{292+60},x:540,scaleX:1,opacity:0,duration:.45,ease:"expo.in"}},{cL[-1][0]-a+0.03:.3f});
{rise('.kh', cL[-1][0]-a+0.35)}    tl.set(".kq",{{opacity:0}},0);
{words_in('kq', 4, [L(t_par2), L(t_par2)+0.25, L(t_ant2)-0.08, L(t_ant2)+0.05])}    tl.fromTo("#k-cal",{{opacity:0,scale:.8,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{L(t_cal)-0.25:.3f});
{out_('#root .w, #k-cal', d-0.3)}""")

# ================= 8 COMPARAR =================
a, d = add("comp", 36.45, 40.0)
L = lambda t: t - a
t_comp, t_bol = wt("comparar"), wt("realmente")
def pcard(i, lab, an, bo, x):
    return f'''<div class="glass pc" id="pc{i}" style="left:{x}px;top:300px;width:440px;height:300px;">
  <div style="position:absolute;left:32px;top:26px;font:900 36px 'Inter';letter-spacing:.06em">{lab}</div>
  <div style="position:absolute;left:32px;top:96px;font:700 24px 'Inter';letter-spacing:.06em;color:rgba(42,34,22,.65)">VALOR ANUNCIADO</div>
  <div style="position:absolute;left:32px;top:132px;width:376px;height:22px;border-radius:11px;background:rgba(42,34,22,.1)"><div class="bar" style="width:{an}%;height:100%;border-radius:11px;background:rgba(42,34,22,.4)"></div></div>
  <div class="bl" style="position:absolute;left:32px;top:184px;font:900 26px 'Inter';letter-spacing:.06em;color:#A97400">ENTRA NO BOLSO</div>
  <div style="position:absolute;left:32px;top:222px;width:376px;height:30px;border-radius:15px;background:rgba(42,34,22,.1)"><div class="bar bg{i}" style="width:{bo}%;height:100%;border-radius:15px;background:linear-gradient(90deg,#E9B21A,#F5B700)"></div></div>
</div>'''
scene("comp", f"""    {pcard(0, "PROPOSTA A", 92, 48, 70)}{pcard(1, "PROPOSTA B", 78, 72, 570)}
    <div class="c mono" id="p-il" style="top:616px;color:rgba(247,240,227,.8);font-size:28px">EXEMPLO ILUSTRATIVO</div>
    <div class="ab" id="p-tag" style="left:790px;top:270px"><span class="chip" style="font-size:28px;padding:8px 18px;background:{INK};color:{GOLD}">COMPARE ISTO</span></div>""",
 f"""    tl.fromTo("#pc0",{{opacity:0,x:-200,rotation:-6}},{{opacity:1,x:0,rotation:0,duration:.6,ease:"expo.out"}},{max(.05,L(t_comp)-0.1):.3f});
    tl.fromTo("#pc1",{{opacity:0,x:200,rotation:6}},{{opacity:1,x:0,rotation:0,duration:.6,ease:"expo.out"}},{max(.05,L(t_comp)+0.08):.3f});
    tl.fromTo(".bar",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:.7,ease:"power3.out",stagger:.08}},{L(t_comp)+0.4:.3f});
    tl.fromTo("#p-il",{{opacity:0}},{{opacity:1,duration:.3}},{L(t_comp)+0.6:.3f});
    tl.to("#pc1",{{borderColor:"#F5B700",boxShadow:"0 0 60px rgba(245,183,0,.6)",scale:1.04,duration:.4,ease:"expo.out"}},{L(t_bol):.3f});
    tl.to("#pc0",{{opacity:.55,scale:.96,duration:.4}},{L(t_bol):.3f});
{pop('#p-tag', L(t_bol)+0.15)}{out_('.pc,#p-il,#p-tag', d-0.3)}""")
CAP_ON.append((t_comp, 39.8))

# ================= 9 PERGUNTA (texto atrás) =================
a, d = add("perg", 40.0, 43.0)
L = lambda t: t - a
t_seu, t_vir, t_prec2, t_ou = wt("seu"), wt("virou"), wt("precatório", after=40), wt("ou")
fsP = fit("PRECATÓRIO?", 930, 260)
topP = 655 - int(fsP * 0.86)
scene("perg", f"""    <div class="c q" style="top:{topP-70}px;font-size:50px">{W("O SEU JÁ VIROU", "p1")}</div>
    <div class="c H" style="top:{topP}px;font-size:{fsP}px;filter:drop-shadow(0 10px 30px rgba(0,0,0,.55))">{W("*PRECATÓRIO?*", "p2", True)}</div>
    <div class="c" style="top:1150px"><span class="chip" id="p-ou" style="background:{CREAM}">OU AINDA NÃO?</span></div>""",
 f"""    tl.set(".p1",{{opacity:0}},0);
{words_in('p1', 4, [L(t_seu)-0.1, L(t_seu), L(t_vir)-0.12, L(t_vir)])}{rise('.p2', L(t_prec2)-0.2, .7)}{pop('#p-ou', L(t_ou)-0.12)}    tl.fromTo("#p-ou",{{rotation:0}},{{rotation:-3,duration:.08,yoyo:true,repeat:5}},{L(t_ou)+0.45:.3f});
    tl.to(".p2",{{yPercent:112,duration:.4,ease:"power3.in"}},{d-0.45:.3f});
{out_('.p1,#p-ou', d-0.22, .2)}""")

# ================= 10 RESPONDE (mão) =================
a, d = add("resp", 43.0, 45.6)
L = lambda t: t - a
t_resp, t_exp = wt("Responde"), wt("explico")
trB = track(43.05, 44.45, "R", 8, maxjump=320)
scene("resp", f"""    <div id="r-b" class="ab"><div style="position:absolute;left:-210px;top:-150px;width:420px;height:120px;border-radius:30px 30px 30px 8px;background:{CREAM};box-shadow:0 18px 50px rgba(0,0,0,.5);display:flex;align-items:center;gap:16px;padding:0 28px;">
      <svg width="50" height="50" viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/><circle class="dt" cx="8.5" cy="10.5" r="1.4" fill="{GOLD}"/><circle class="dt" cx="12" cy="10.5" r="1.4" fill="{GOLD}"/><circle class="dt" cx="15.5" cy="10.5" r="1.4" fill="{GOLD}"/></svg>
      <span style="font:900 40px 'Inter';letter-spacing:.03em;color:{INK};white-space:nowrap">RESPONDE AQUI</span></div></div>
    <div class="c q" style="top:300px">{W("EU TE EXPLICO", "r1")}</div>
    <div class="c H" style="top:366px;font-size:{fit('O PRÓXIMO PASSO', 940, 110)}px">{W("O *PRÓXIMO* *PASSO*", "r2", True)}</div>""",
 js_track("#r-b", trB, a, dy=-20, clampy=(1180, 1600), clampx=(260, 820)) +
 f"""    tl.set("#r-b",{{opacity:0}},0);
    tl.fromTo("#r-b",{{opacity:0,scale:.3,transformOrigin:"0% 100%"}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2)"}},{max(0.05, L(t_resp)):.3f});
    tl.fromTo(".dt",{{opacity:.2}},{{opacity:1,duration:.2,stagger:.1,yoyo:true,repeat:7,ease:"none"}},{max(0.05, L(t_resp))+0.4:.3f});
    tl.set(".r1",{{opacity:0}},0);
{words_in('r1', 3, [L(t_exp)-0.35, L(t_exp)-0.2, L(t_exp)])}{rise('.r2', L(t_exp)+0.25)}{out_('#root .w, #r-b', d-0.25)}""")

# ================= 11 FINAL =================
a, d = add("final", 45.6, DUR)
ig = f'<svg width="54" height="54" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="{INK}" stroke-width="2.2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="{INK}" stroke-width="2.2"/><circle cx="17.4" cy="6.6" r="1.3" fill="{INK}"/></svg>'
wa = f'<svg width="58" height="58" viewBox="0 0 24 24"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linejoin="round"/><path d="M9 8.5c0 3.6 2.9 6.5 6.5 6.5l1-1.6-2-1-1 .9a5 5 0 0 1-2.8-2.8l.9-1-1-2z" fill="{GOLD}"/></svg>'
scene("final", f"""    <div id="f-bg" class="ab" style="left:0;top:0;width:1080px;height:1920px;background:radial-gradient(120% 80% at 50% 38%,#2A2012 0%,#140F08 55%,#070503 100%);"></div>
    <div id="f-cam" class="ab" style="left:0;top:0;width:1080px;height:1920px">
      <div class="c" style="top:330px;height:340px">
        <div style="position:relative;width:320px;height:320px;margin:0 auto">
          <svg id="f-ring" width="320" height="320" viewBox="0 0 320 320" style="position:absolute;inset:0;overflow:visible"><circle cx="160" cy="160" r="154" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round" stroke-dasharray="967.6" stroke-dashoffset="967.6" transform="rotate(-90 160 160)"/></svg>
          <div id="f-pic" style="position:absolute;left:22px;top:22px;width:276px;height:276px;border-radius:50%;background:radial-gradient(circle at 50% 35%,#2E2414,#120D07);display:flex;align-items:center;justify-content:center;"><svg width="150" height="150" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="{GOLD}" stroke-width="1.8"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="{GOLD}" stroke-width="1.8"/><circle cx="17.4" cy="6.6" r="1.2" fill="{GOLD}"/></svg></div>
        </div>
      </div>
      <div class="c H" style="top:690px;font-size:{fit('@viniciuscaesar_',900,86)}px;color:{CREAM}">{W("@viniciuscaesar_","fh",True)}</div>
      <div class="c" id="f-sub" style="top:790px;font:700 40px 'Inter';letter-spacing:.04em;color:rgba(247,240,227,.82)">COMPRA E VENDA DE PRECATÓRIOS</div>
      <div class="c" style="top:880px"><div id="f-div" style="width:560px;height:2px;margin:0 auto;background:linear-gradient(90deg,transparent,{GOLD},transparent)"></div></div>
      <div class="c" style="top:905px">
        <div id="f-btn" style="position:relative;display:inline-flex;align-items:center;justify-content:center;width:760px;height:116px;border-radius:999px;background:linear-gradient(180deg,#FFE08A,{GOLD} 60%,#E0A000);box-shadow:0 18px 50px rgba(245,183,0,.35);">
          <div id="f-b1" style="position:absolute;display:flex;align-items:center;gap:16px;white-space:nowrap;font:900 40px 'Inter';letter-spacing:.04em;color:{INK}">{ig}SEGUIR NO INSTAGRAM</div>
          <div id="f-b2" style="position:absolute;display:flex;align-items:center;gap:16px;white-space:nowrap;font:900 44px 'Inter';letter-spacing:.06em;color:{INK};opacity:0"><svg width="46" height="46" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>SEGUINDO</div>
        </div>
      </div>
      <div class="c" style="top:1045px">
        <div id="f-wa" style="display:inline-flex;align-items:center;gap:22px;padding:22px 40px;border-radius:30px;border:2px solid rgba(245,183,0,.6);background:rgba(247,240,227,.06)">
          {wa}<div style="text-align:left"><div style="font:700 28px 'Inter';letter-spacing:.12em;color:rgba(247,240,227,.72)">FALE COMIGO NO WHATSAPP</div><div style="font:900 52px 'Inter';letter-spacing:.01em;color:{CREAM}">(82) 99129-4358</div></div>
        </div>
      </div>
      <div class="c" id="f-end" style="top:1208px;font:800 28px 'Inter';letter-spacing:.1em;color:rgba(247,240,227,.75)">SIGA PARA ACOMPANHAR AS NOVIDADES</div>
    </div>""",
 f"""    tl.fromTo("#f-bg",{{clipPath:"circle(0% at 50% 62%)"}},{{clipPath:"circle(150% at 50% 62%)",duration:.75,ease:"power3.inOut"}},0);
    tl.fromTo("#f-cam",{{scale:1.2,filter:"blur(14px)",opacity:0}},{{scale:1,filter:"blur(0px)",opacity:1,duration:.8,ease:"expo.out"}},0.3);
    tl.fromTo("#f-pic",{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.7,ease:"expo.out"}},0.4);
    tl.fromTo("#f-ring circle",{{strokeDashoffset:967.6}},{{strokeDashoffset:0,duration:1.1,ease:"power2.inOut"}},0.5);
{rise('.fh', 0.85)}    tl.fromTo("#f-sub",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:.4,ease:"power3.out"}},1.1);
    tl.fromTo("#f-div",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"power2.inOut"}},1.3);
    tl.fromTo("#f-btn",{{opacity:0,y:40,scale:.9}},{{opacity:1,y:0,scale:1,duration:.6,ease:"expo.out"}},1.5);
    tl.fromTo("#f-wa",{{opacity:0,y:40,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.6,ease:"expo.out"}},1.9);
    tl.to("#f-btn",{{scale:.93,duration:.1,ease:"power2.in"}},2.3);
    tl.to("#f-btn",{{scale:1,duration:.4,ease:"back.out(2)"}},2.4);
    tl.to("#f-b1",{{opacity:0,y:-20,duration:.15}},2.4);
    tl.fromTo("#f-b2",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3,ease:"expo.out"}},2.48);
    tl.to("#f-btn",{{background:"linear-gradient(180deg,#FBF5EA,#F1E6CF 60%,#E6D6B6)",duration:.25}},2.4);
    tl.fromTo("#f-end",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.6,ease:"expo.out"}},2.6);""")

# ================= LEGENDAS =================
groups = []
cur = []
for x in WORDS:
    if not any(s - 0.05 <= x["s"] < e for s, e in CAP_ON):
        if cur: groups.append(cur); cur = []
        continue
    cur.append(x)
    if len(cur) >= 3 or x["w"][-1] in ",.?" or (len(cur) >= 2 and len("".join(c["w"] for c in cur)) > 16):
        groups.append(cur); cur = []
if cur: groups.append(cur)
KEY = {"vigor", "705", "cnj", "cessão", "brasil", "inteiro", "qualquer", "coisa", "tabelião", "acordo", "direto", "vigente", "conta", "titular", "comparar", "propostas", "bolso", "valor"}
cap_html, cap_js = "", ""
for gi, g in enumerate(groups):
    spans = ""
    for wi, x in enumerate(g):
        k = re.sub(r"[^\wÀ-ú]", "", x["w"]).lower() in KEY
        spans += f'<span class="cw g{gi}w{wi}" style="{"color:#F5B700;" if k else ""}">{esc(x["w"].upper())}</span> '
    cap_html += f'    <div class="cg" id="g{gi}">{spans.strip()}</div>\n'
    s = g[0]["s"]; e = min(g[-1]["e"] + 0.15, groups[gi + 1][0]["s"] - 0.02) if gi + 1 < len(groups) else g[-1]["e"] + 0.2
    cap_js += f'    tl.fromTo("#g{gi}",{{opacity:0,scale:.86,y:16}},{{opacity:1,scale:1,y:0,duration:.18,ease:"back.out(2)"}},{s:.3f});\n'
    for wi, x in enumerate(g):
        cap_js += f'    tl.fromTo(".g{gi}w{wi}",{{opacity:.38}},{{opacity:1,duration:.08}},{x["s"]:.3f});\n'
    cap_js += f'    tl.to("#g{gi}",{{opacity:0,duration:.1}},{e:.3f});\n'
scene("captions", cap_html, "    tl.set('.cg',{opacity:0},0);\n" + cap_js,
      ".cg{position:absolute;left:60px;right:60px;top:1150px;text-align:center;font-family:'MontserratV';font-weight:900;font-size:62px;letter-spacing:-.01em;line-height:1.1;color:#FBF5EA;text-shadow:0 4px 0 rgba(0,0,0,.35),0 6px 22px rgba(0,0,0,.75);}")

# ================= ÍNDICE =================
FL = [3.92, 18.42, 39.9]  # flashes curtos (fora das janelas de texto atrás)
hosts = "\n".join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:5"></div>' for c, a, b in S)
fjs = "".join(f'      tl.set("#flash",{{opacity:.85}},{t:.3f});\n      tl.to("#flash",{{opacity:0,duration:.22,ease:"power2.out"}},{t+0.02:.3f});\n' for t in FL)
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
      #flash{{position:absolute;inset:0;background:#FFF6E2;opacity:0;}}
      #leak{{position:absolute;left:-900px;top:-200px;width:900px;height:2400px;background:linear-gradient(90deg,transparent,rgba(255,196,60,.55),rgba(255,240,200,.7),rgba(255,196,60,.55),transparent);transform-origin:50% 50%;}}
      #dim{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.45) 0%,rgba(0,0,0,0) 34%,rgba(0,0,0,0) 72%,rgba(0,0,0,.35) 100%);}}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
      <div id="dim" data-layout-ignore style="z-index:1"></div>
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="45.6" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:4"></div>
      <div id="leak" data-layout-ignore style="z-index:8"></div>
      <div id="flash" data-layout-ignore style="z-index:9"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{fjs}      tl.set("#leak",{{x:0,rotation:14}},0);
      tl.fromTo("#leak",{{x:0}},{{x:2900,duration:.7,ease:"power2.inOut",immediateRender:false}},10.62);
      tl.fromTo("#leak",{{x:0}},{{x:2900,duration:.75,ease:"power2.inOut",immediateRender:false}},31.95);
      tl.fromTo("#leak",{{x:0}},{{x:2900,duration:.7,ease:"power2.inOut",immediateRender:false}},36.22);
      tl.set("#dim",{{opacity:1}},0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{P}/index.html", "w").write(idx)
json.dump({"words": WORDS, "scenes": S, "cap_on": CAP_ON}, open(f"{P}/../plan.json", "w"), ensure_ascii=False, indent=1)
print("cenas", [(c, round(a, 2), round(b, 2)) for c, a, b in S])
print("grupos de legenda", len(groups))
