import sys, os, html, random
from PIL import ImageFont
P = sys.argv[1]; DUR = 42.0
os.makedirs(f"{P}/compositions", exist_ok=True)
MONT = f"{P}/assets/fonts/Montserrat.ttf"
esc = html.escape
CREAM="#F7F0E3"; INK="#2A2216"; GOLD="#F5B700"; GOLDD="#A97400"
def fit(text, maxw, cap, wght=900, ls=-0.02):
    f = ImageFont.truetype(MONT, 100); f.set_variation_by_axes([wght])
    w = f.getlength(text) + ls*100*(len(text)-1)
    return int(min(cap, maxw / w * 100))
CSS = f"""
@font-face{{font-family:'MontserratV';src:url('assets/fonts/Montserrat.ttf');font-weight:100 900;}}
#root{{position:absolute;inset:0;font-family:'Inter',sans-serif;color:{CREAM};}}
.c{{position:absolute;left:0;right:0;text-align:center;}}
.H{{font-family:'MontserratV';font-weight:900;letter-spacing:-.025em;line-height:.98;white-space:nowrap;}}
.q{{font:700 40px 'Inter';letter-spacing:.06em;color:rgba(247,240,227,.86);}}
.g{{background:linear-gradient(180deg,#FFE79A 0%,#F7BE12 50%,#C98A00 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 8px 30px rgba(245,183,0,.35));}}
.w{{display:inline-block;}}
.m .g{{filter:none;}}
.m{{display:inline-block;overflow:hidden;padding:0 .05em .1em;margin:0 -.05em -.1em;vertical-align:top;}}
.chip{{display:inline-flex;align-items:center;gap:12px;padding:12px 26px;border-radius:999px;background:{GOLD};color:{INK};font:900 30px 'Inter';letter-spacing:.1em;}}
.paper{{background:linear-gradient(170deg,#FFFBF3,#F3E9D6);color:{INK};border-radius:28px;box-shadow:0 40px 90px rgba(0,0,0,.55), inset 0 1px 0 #fff;}}
"""
def W(text, cls, mask=False, gold_words=()):
    out=[]
    for i,w in enumerate(text.split()):
        g = w.startswith("*"); w=w.strip("*")
        s=f'<span class="w {cls}"><span class="{"g" if g else ""}">{esc(w)}</span></span>'
        out.append(f'<span class="m">{s}</span>' if mask else s)
    return " ".join(out)
def scene(cid, body, js, css=""):
    open(f"{P}/compositions/{cid}.html","w").write(f"""<template>
  <style>{CSS}{css}</style>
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
def slam(sel,t,st=.06): return f'    tl.fromTo("{sel}",{{opacity:0,scale:1.6,filter:"blur(18px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.38,ease:"expo.out",stagger:{st}}},{t});\n'
def mask(sel,t,st=.07): return f'    tl.fromTo("{sel}",{{yPercent:115}},{{yPercent:0,duration:.6,ease:"expo.out",stagger:{st}}},{t});\n'
def blurin(sel,t,st=.07): return f'    tl.fromTo("{sel}",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:.28,ease:"power3.out",stagger:{st}}},{t});\n'
def shake(sel,t,amp=14,n=6):
    random.seed(int(t*100)); s=""
    for k in range(n):
        s+=f'    tl.to("{sel}",{{x:{random.uniform(-amp,amp):.1f},y:{random.uniform(-amp,amp):.1f},duration:.035,ease:"none"}},{t+k*0.035:.3f});\n'
    return s+f'    tl.to("{sel}",{{x:0,y:0,duration:.06,ease:"none"}},{t+n*0.035:.3f});\n'
S=[]
def add(cid,a,b): S.append((cid,a,b)); return b-a

# ---------- S1 GANCHO (0-3) ----------
d=add("gancho",0,3.0)
f1=fit("PRECATÓRIO?",940,190); f2=fit("O CNJ",900,260); f3=fit("MUDOU AS REGRAS.",940,150)
scene("gancho",f"""    <div id="g-cam" style="position:absolute;inset:0;transform-origin:50% 46%;">
      <div id="g-a" class="c" style="top:640px;">
        <div class="q" style="font-size:54px;letter-spacing:.04em;color:{CREAM}">VAI VENDER SEU</div>
        <div class="H g" style="font-size:{f1}px;margin-top:10px">PRECATÓRIO?</div>
      </div>
      <div id="g-b" class="c" style="top:470px;opacity:0">
        <div class="H" style="font-size:{f2}px">{W("O CNJ","gb1")}</div>
        <div class="H" style="font-size:{f3}px;margin-top:6px">{W("*MUDOU* *AS* *REGRAS.*","gb2")}</div>
      </div>
      <div id="g-doc" class="paper" style="position:absolute;left:110px;top:910px;width:860px;height:250px;display:flex;align-items:center;gap:30px;padding:0 44px;opacity:0">
        <svg width="130" height="130" viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="none" stroke="{GOLDD}" stroke-width="5"/><circle cx="50" cy="50" r="34" fill="none" stroke="{GOLDD}" stroke-width="2" stroke-dasharray="4 4"/><text x="50" y="58" text-anchor="middle" font-family="Inter" font-weight="900" font-size="22" fill="{GOLDD}">CNJ</text></svg>
        <div style="text-align:left"><div style="font:800 28px 'Inter';letter-spacing:.14em;color:rgba(42,34,22,.6)">RESOLUÇÃO CNJ</div><div style="font-family:'MontserratV';font-weight:900;font-size:80px;letter-spacing:-.03em;line-height:1;white-space:nowrap">Nº 705/2026</div></div>
      </div>
    </div>""",
f"""    tl.fromTo("#g-a",{{scale:1.04}},{{scale:1,duration:.9,ease:"power2.out"}},0);
    tl.set("#g-a",{{opacity:0}},0.95);
    tl.set("#g-b",{{opacity:1}},0.95);
{slam(".gb1",0.95,.05)}{slam(".gb2",1.25,.07)}{shake("#g-cam",1.0)}    tl.fromTo("#g-doc",{{opacity:0,scale:2.4,rotation:-14}},{{opacity:1,scale:1,rotation:-4,duration:.3,ease:"power4.in"}},1.5);
{shake("#g-cam",1.8,18,5)}    tl.to("#g-cam",{{scale:7,filter:"blur(14px)",opacity:0,duration:.33,ease:"power3.in"}},2.67);""")

# ---------- S2 NOVA REGRA (3-8) ----------
d=add("regra",3.0,8.0)
scene("regra",f"""    <div id="r-cam" style="position:absolute;inset:0;">
      <div class="c" style="top:320px;"><div class="q" style="font-size:38px;letter-spacing:.03em">{W("AGORA, A CESSÃO SÓ PRODUZ EFEITOS","rq1")}</div><div class="q" style="margin-top:8px;font-size:38px;letter-spacing:.03em">{W("PERANTE O TRIBUNAL SE CUMPRIR","rq2")}</div></div>
      <div class="c" style="top:440px;height:470px;overflow:hidden;" data-layout-allow-overflow>
        <div id="r-roll" class="H" style="font-size:430px;line-height:470px;">
          <div><span class="g">0</span></div><div><span class="g">1</span></div><div><span class="g">2</span></div><div><span class="g">3</span></div><div><span class="g">4</span></div><div><span class="g">5</span></div><div><span class="g">6</span></div>
        </div>
      </div>
      <div class="c H" style="top:920px;font-size:{fit('REQUISITOS',900,130)}px">{W("REQUISITOS","rr",True)}</div>
      <div class="c" style="top:1050px;"><span class="chip" id="r-chip">CUMULATIVOS</span></div>
      <div class="c" id="r-ct" style="top:1150px;font:800 44px 'Inter';letter-spacing:.02em;">
        <span id="r-cp" style="position:relative;display:inline-block;color:rgba(247,240,227,.75)">CONTRATO PARTICULAR<span id="r-x" style="position:absolute;left:-6px;right:-6px;top:50%;height:7px;margin-top:-3px;border-radius:4px;background:#FF5A4E"></span></span>
        <span id="r-nb" class="g" style="display:inline-block;font-family:'MontserratV';font-weight:900;margin-left:10px">NÃO BASTA.</span>
      </div>
    </div>""",
f"""    tl.fromTo("#r-cam",{{scale:.55,filter:"blur(16px)",opacity:0}},{{scale:1,filter:"blur(0px)",opacity:1,duration:.55,ease:"expo.out"}},0);
{blurin(".rq1",0.15)}{blurin(".rq2",0.55)}    tl.fromTo("#r-roll",{{y:0}},{{y:-470*6,duration:1.1,ease:"expo.out"}},1.05);
{mask(".rr",1.6)}    tl.fromTo("#r-chip",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.4,ease:"expo.out"}},2.0);
    tl.fromTo("#r-cp",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.4,ease:"expo.out"}},3.0);
    tl.fromTo("#r-x",{{scaleX:0,transformOrigin:"0 50%"}},{{scaleX:1,duration:.25,ease:"power3.out"}},3.5);
    tl.fromTo("#r-nb",{{opacity:0,scale:1.6,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.35,ease:"expo.out"}},3.7);
    tl.to("#r-cam",{{x:-1100,filter:"blur(22px)",duration:.26,ease:"power3.in"}},4.74);""")

# ---------- S3 OS 6 REQUISITOS (8-19) ----------
d=add("passos",8.0,19.0)
items=["Escritura pública","Comunicação notarial, quando cabível","Registro eletrônico","Comunicação à Central Nacional de Cessões","Comunicação à entidade devedora","Homologação pelo tribunal"]
T=[0.6+i*1.55 for i in range(6)]
rows=""
for i,t in enumerate(items):
    rows+=f"""        <div class="st" id="p-r{i}" style="top:{i*124}px"><div class="nb" id="p-n{i}">{i+1}</div><div class="lb">{esc(t)}</div>
          <svg class="ok" id="p-k{i}" width="44" height="44" viewBox="0 0 44 44"><circle cx="22" cy="22" r="20" fill="{GOLD}"/><path d="M12 22.5l7 7 13-14" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
"""
js=f'    tl.fromTo("#p-cam",{{x:1100,filter:"blur(22px)"}},{{x:0,filter:"blur(0px)",duration:.34,ease:"expo.out"}},0);\n'
js+=mask(".pt",0.1)+'    tl.fromTo("#p-chip",{opacity:0,scale:.7},{opacity:1,scale:1,duration:.4,ease:"expo.out"},0.05);\n'
js+='    tl.fromTo("#p-line",{scaleY:0},{scaleY:0,duration:.01},0);\n'
for i,t in enumerate(T):
    js+=f'    tl.fromTo("#p-r{i}",{{opacity:0,x:80,filter:"blur(10px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"expo.out"}},{t:.2f});\n'
    js+=f'    tl.fromTo("#p-n{i}",{{backgroundColor:"rgba(247,240,227,.12)",color:"{CREAM}"}},{{backgroundColor:"{GOLD}",color:"{INK}",duration:.25}},{t+0.15:.2f});\n'
    js+=f'    tl.to("#p-line",{{scaleY:{(i+1)/6:.4f},duration:.5,ease:"power2.inOut"}},{t:.2f});\n'
    js+=f'    tl.fromTo("#p-k{i}",{{scale:0,rotation:-90,transformOrigin:"50% 50%"}},{{scale:1,rotation:0,duration:.4,ease:"back.out(1.7)"}},{t+0.9:.2f});\n'
js+='    tl.fromTo("#p-src",{opacity:0,y:12},{opacity:1,y:0,duration:.5,ease:"expo.out"},6.4);\n'
js+='    tl.to("#p-list",{scale:1.03,duration:.6,ease:"expo.out"},9.9);\n'
scene("passos",f"""    <div id="p-cam" style="position:absolute;inset:0;">
      <div class="c" style="top:300px;"><span class="chip" id="p-chip">RESOLUÇÃO CNJ Nº 705/2026</span></div>
      <div class="c H" style="top:380px;font-size:{fit('OS 6 REQUISITOS',920,104)}px">{W("OS *6* REQUISITOS","pt",True)}</div>
      <div id="p-list" style="position:absolute;left:80px;right:80px;top:500px;height:740px;">
        <div style="position:absolute;left:37px;top:20px;width:6px;height:660px;border-radius:3px;background:rgba(247,240,227,.12)"></div>
        <div id="p-line" style="position:absolute;left:37px;top:20px;width:6px;height:660px;border-radius:3px;background:linear-gradient({GOLD},#FFE08A);transform-origin:50% 0"></div>
{rows}      </div>
      <div class="c" id="p-src" style="top:1196px;font:600 28px 'Inter';color:rgba(247,240,227,.6)">Fonte: Resolução CNJ nº 705, de 16 de novembro de 2026</div>
    </div>""", js+'    tl.to("#p-cam",{scale:1.15,opacity:0,filter:"blur(12px)",duration:.3,ease:"power3.in"},10.7);\n',
f""".st{{position:absolute;left:0;right:0;height:100px;display:flex;align-items:center;gap:26px;padding:0 26px 0 0;}}
.nb{{width:80px;height:80px;flex:none;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 38px 'Inter';border:2px solid rgba(245,183,0,.7);}}
.lb{{flex:1;font:800 40px 'Inter';line-height:1.1;color:{CREAM};}}
.ok{{flex:none;}}""")

# ---------- S4 ESCRITURA (19-26) ----------
d=add("escritura",19.0,26.0)
rowsE=[("Preço",1.25),("Deságio",2.05),("Valor líquido que você recebe",2.85)]
rh=""; js=""
for i,(t,tt) in enumerate(rowsE):
    rh+=f"""        <div class="er" id="e-r{i}" style="top:{236+i*104}px"><div class="hl" id="e-h{i}"></div><span class="lbl">{esc(t)}</span><span class="dots"></span><span class="tag" id="e-t{i}">INFORMADO</span></div>
"""
    js+=f'    tl.fromTo("#e-r{i}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.45,ease:"expo.out"}},{tt:.2f});\n'
    js+=f'    tl.fromTo("#e-h{i}",{{scaleX:0}},{{scaleX:1,duration:.45,ease:"power2.inOut"}},{tt+0.15:.2f});\n'
    js+=f'    tl.fromTo("#e-t{i}",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.3,ease:"expo.out"}},{tt+0.45:.2f});\n'
scene("escritura",f"""    <div id="e-cam" style="position:absolute;inset:0;">
      <div class="c" style="top:330px;"><div class="q">{W("E A ESCRITURA PRECISA","eq")}</div><div class="H" style="font-size:{fit('MOSTRAR TUDO',900,112)}px;margin-top:6px">{W("*MOSTRAR* *TUDO*","eh",True)}</div></div>
      <div id="e-doc" class="paper" style="position:absolute;left:90px;top:540px;width:900px;height:690px;">
        <div style="position:absolute;top:56px;left:0;right:0;text-align:center;font-family:'Playfair Display';font-weight:700;font-size:50px;letter-spacing:.02em">Escritura Pública de Cessão</div>
        <div style="position:absolute;top:140px;left:220px;right:220px;height:2px;background:{GOLDD};opacity:.5"></div>
        <div style="position:absolute;top:175px;left:0;right:0;text-align:center;font:700 28px 'Inter';letter-spacing:.18em;color:rgba(42,34,22,.6)">QUADRO RESUMO</div>
{rh}        <div id="e-stamp" style="position:absolute;left:150px;right:150px;top:560px;height:96px;border:5px solid {GOLDD};border-radius:16px;display:flex;align-items:center;justify-content:center;text-align:center;font:900 28px 'Inter';letter-spacing:.06em;color:{GOLDD};line-height:1.15">PAGAMENTO NA CONTA<br>DO PRÓPRIO CEDENTE</div>
      </div>
    </div>""",
f"""    tl.fromTo("#e-doc",{{opacity:0,y:420,rotationX:55,transformPerspective:1400,transformOrigin:"50% 100%"}},{{opacity:1,y:0,rotationX:0,duration:.9,ease:"expo.out"}},0.4);
{blurin(".eq",0.35)}{mask(".eh",0.6)}{js}    tl.fromTo("#e-stamp",{{opacity:0,scale:2.2,rotation:-12}},{{opacity:1,scale:1,rotation:-3,duration:.28,ease:"power4.in"}},4.1);
{shake("#e-doc",4.38,9,4)}    tl.to("#e-cam",{{scale:1.05,duration:2.2,ease:"none"}},4.5);""",
f""".er{{position:absolute;left:60px;right:60px;height:84px;display:flex;align-items:center;gap:16px;font:800 34px 'Inter';white-space:nowrap;}}
.lbl,.tag,.dots{{position:relative;z-index:1;}}
.dots{{flex:1;height:3px;margin-top:14px;background:repeating-linear-gradient(90deg,rgba(42,34,22,.3) 0 6px,transparent 6px 14px);}}
.tag{{font:900 28px 'Inter';letter-spacing:.12em;color:{INK};background:{GOLD};padding:8px 14px;border-radius:10px;}}
.hl{{position:absolute;left:-14px;right:-14px;top:0;bottom:0;border-radius:14px;background:rgba(245,183,0,.16);transform-origin:0 50%;z-index:0;}}""")

# ---------- S5 VIRADA (26-33) ----------
d=add("virada",26.0,33.0)
fA=fit("NÃO PRODUZ EFEITOS",940,120); fB=fit("ANTECIPE",940,230); fC=fit("COM QUEM DOMINA",940,120)
glitch="".join(f'    tl.set("#v-r",{{x:{dx},opacity:{o}}},{t:.3f});tl.set("#v-b",{{x:{-dx},opacity:{o}}},{t:.3f});\n' for t,dx,o in [(1.55,14,.8),(1.6,-10,.8),(1.66,6,.6),(1.72,0,0),(2.4,12,.8),(2.45,-8,.7),(2.5,0,0)])
scene("virada",f"""    <div id="v-1" style="position:absolute;inset:0;">
      <div class="c" style="top:520px"><div class="q" style="font-size:52px">{W("SEM ESSES REQUISITOS,","v1q")}</div><div class="H" style="font-size:{fit('A CESSÃO',900,170)}px;margin-top:10px">{W("A CESSÃO","v1h",True)}</div></div>
      <div class="c" style="top:800px">
        <div style="position:relative;display:inline-block">
          <div id="v-r" class="H" style="position:absolute;inset:0;font-size:{fA}px;color:#FF3B5C;mix-blend-mode:screen;opacity:0">NÃO PRODUZ EFEITOS</div>
          <div id="v-b" class="H" style="position:absolute;inset:0;font-size:{fA}px;color:#3BE0FF;mix-blend-mode:screen;opacity:0">NÃO PRODUZ EFEITOS</div>
          <div id="v-m" class="H" style="position:relative;font-size:{fA}px;color:#FF6A55">NÃO PRODUZ EFEITOS</div>
        </div>
        <div class="q" id="v-pt" style="margin-top:18px;font-size:44px">PERANTE O TRIBUNAL.</div>
      </div>
    </div>
    <div id="v-2" style="position:absolute;inset:0;opacity:0">
      <div class="c" style="top:470px"><div class="q" style="font-size:52px">{W("POR ISSO,","v2q")}</div></div>
      <div class="c H" style="top:560px;font-size:{fB}px">{W("*ANTECIPE*","v2a")}</div>
      <div class="c H" style="top:{560+int(fB*1.02)}px;font-size:{fC}px">{W("COM QUEM DOMINA","v2b",True)}</div>
      <div class="c H" style="top:{560+int(fB*1.02)+int(fC*1.05)}px;font-size:{fC}px">{W("*CADA* *ETAPA.*","v2c",True)}</div>
    </div>""",
f"""{blurin(".v1q",0.15)}{mask(".v1h",0.5)}    tl.fromTo("#v-m",{{opacity:0,scale:1.4,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.35,ease:"expo.out"}},1.5);
{glitch}{shake("#v-1",1.52,12,5)}    tl.fromTo("#v-pt",{{opacity:0}},{{opacity:1,duration:.4}},2.0);
    tl.set("#v-1",{{opacity:0}},3.55);
    tl.set("#v-2",{{opacity:1}},3.55);
{blurin(".v2q",3.6)}{slam(".v2a",3.95)}{shake("#v-2",4.0,16,5)}{mask(".v2b",4.45)}{mask(".v2c",4.85)}    tl.to("#v-2",{{scale:.25,opacity:0,filter:"blur(16px)",duration:.35,ease:"power3.in"}},6.65);""")

# ---------- S6 FECHAMENTO (33-42) ----------
d=add("final",33.0,DUR)
ig=f'<svg width="54" height="54" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="{INK}" stroke-width="2.2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="{INK}" stroke-width="2.2"/><circle cx="17.4" cy="6.6" r="1.3" fill="{INK}"/></svg>'
wa=f'<svg width="58" height="58" viewBox="0 0 24 24"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linejoin="round"/><path d="M9 8.5c0 3.6 2.9 6.5 6.5 6.5l1-1.6-2-1-1 .9a5 5 0 0 1-2.8-2.8l.9-1-1-2z" fill="{GOLD}"/></svg>'
scene("final",f"""    <div id="f-cam" style="position:absolute;inset:0;">
      <div class="c" style="top:330px;height:340px">
        <div style="position:relative;width:320px;height:320px;margin:0 auto">
          <svg id="f-ring" width="320" height="320" viewBox="0 0 320 320" style="position:absolute;inset:0;overflow:visible"><circle cx="160" cy="160" r="154" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round" stroke-dasharray="967.6" stroke-dashoffset="967.6" transform="rotate(-90 160 160)"/></svg>
          <img id="f-pic" src="assets/perfil.jpg" style="position:absolute;left:22px;top:22px;width:276px;height:276px;border-radius:50%;object-fit:cover;"/>
        </div>
      </div>
      <div class="c H" style="top:690px;font-size:{fit('@viniciuscaesar_',900,86)}px">{W("@viniciuscaesar_","fh",True)}</div>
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
f"""    tl.fromTo("#f-end",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.6,ease:"expo.out"}},4.0);
    tl.fromTo("#f-cam",{{scale:1.25,filter:"blur(14px)",opacity:0}},{{scale:1,filter:"blur(0px)",opacity:1,duration:.8,ease:"expo.out"}},0);
    tl.fromTo("#f-pic",{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.7,ease:"expo.out"}},0.15);
    tl.fromTo("#f-ring circle",{{strokeDashoffset:967.6}},{{strokeDashoffset:0,duration:1.1,ease:"power2.inOut"}},0.25);
{mask(".fh",0.7)}    tl.fromTo("#f-sub",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:.4,ease:"power3.out"}},1.05);
    tl.fromTo("#f-div",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"power2.inOut"}},1.3);
    tl.fromTo("#f-btn",{{opacity:0,y:40,scale:.9}},{{opacity:1,y:0,scale:1,duration:.6,ease:"expo.out"}},1.6);
    tl.to("#f-btn",{{scale:.93,duration:.1,ease:"power2.in"}},3.2);
    tl.to("#f-btn",{{scale:1,duration:.4,ease:"back.out(2)"}},3.3);
    tl.to("#f-b1",{{opacity:0,y:-20,duration:.15}},3.3);
    tl.fromTo("#f-b2",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3,ease:"expo.out"}},3.38);
    tl.to("#f-btn",{{background:"linear-gradient(180deg,#FBF5EA,#F1E6CF 60%,#E6D6B6)",duration:.25}},3.3);
    tl.fromTo("#f-wa",{{opacity:0,y:40,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.6,ease:"expo.out"}},2.2);""")

# ---------- ROOT ----------
random.seed(11)
grain="".join(f'      tl.set("#grain",{{x:{random.randint(-60,0)},y:{random.randint(-60,0)}}},{i/12:.3f});\n' for i in range(int(DUR*12)))
hosts="\n".join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:5"></div>' for c,a,b in S)
idx=f"""<!doctype html>
<html lang="pt-BR" data-resolution="portrait" data-composition-variables='[{{"id":"instagram","type":"string","label":"Instagram","default":"@viniciuscaesar_"}},{{"id":"whatsapp","type":"string","label":"WhatsApp","default":"(82) 99129-4358"}}]'>
  <head>
    <meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face{{font-family:'MontserratV';src:url('assets/fonts/Montserrat.ttf');font-weight:100 900;}}
      *{{margin:0;padding:0;box-sizing:border-box;}}
      html,body{{width:1080px;height:1920px;overflow:hidden;background:#0B0905;}}
      #root{{position:relative;width:100%;height:100%;overflow:hidden;}}
      #bg{{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 38%,#2A2012 0%,#140F08 55%,#070503 100%);}}
      .orb{{position:absolute;border-radius:50%;filter:blur(90px);}}
      #grain{{position:absolute;left:0;top:0;width:1140px;height:1980px;background:url('assets/grain.png');background-size:540px 960px;opacity:.07;mix-blend-mode:overlay;}}
      #vig{{position:absolute;inset:0;background:radial-gradient(90% 70% at 50% 45%,transparent 55%,rgba(0,0,0,.65) 100%);}}
      #flash{{position:absolute;inset:0;background:#FFF6E2;opacity:0;}}
      #flood{{position:absolute;inset:0;background:linear-gradient(170deg,#FFE08A,#F5B700 55%,#C98A00);clip-path:circle(0% at 50% 50%);}}
      .sl{{position:absolute;left:0;width:1080px;height:640px;background:#F7F0E3;}}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="bg" data-layout-ignore></div>
      <div id="o1" class="orb" data-layout-ignore style="left:-200px;top:200px;width:700px;height:700px;background:rgba(245,183,0,.22)"></div>
      <div id="wm" data-layout-ignore style="position:absolute;left:0;right:0;top:1290px;text-align:center;font-family:'MontserratV';font-weight:900;font-size:520px;letter-spacing:-.04em;line-height:1;color:transparent;-webkit-text-stroke:3px rgba(245,183,0,.16);">705</div>
      <div id="o2" class="orb" data-layout-ignore style="left:600px;top:1100px;width:800px;height:800px;background:rgba(255,214,130,.14)"></div>
{hosts}
      <div id="flood" data-layout-ignore style="z-index:8"></div>
      <div id="s1" class="sl" data-layout-ignore style="top:0;z-index:8"></div>
      <div id="s2" class="sl" data-layout-ignore style="top:640px;z-index:8;background:#F5B700"></div>
      <div id="s3" class="sl" data-layout-ignore style="top:1280px;z-index:8"></div>
      <div id="vig" data-layout-ignore style="z-index:9"></div>
      <div id="grain" data-layout-ignore style="z-index:10"></div>
      <div id="flash" data-layout-ignore style="z-index:11"></div>
      <audio id="trilha" class="clip" src="assets/trilha.wav" data-start="0" data-duration="{DUR}" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#o1",{{x:0,y:0}},{{x:520,y:700,duration:{DUR},ease:"sine.inOut"}},0);
      tl.fromTo("#wm",{{x:-60,opacity:1}},{{x:60,duration:32.6,ease:"none"}},0);
      tl.to("#wm",{{opacity:0,y:120,duration:.5,ease:"power2.in"}},32.6);
      tl.fromTo("#o2",{{x:0,y:0}},{{x:-640,y:-760,duration:{DUR},ease:"sine.inOut"}},0);
      // flashes nos impactos
""" + "".join(f'      tl.set("#flash",{{opacity:{o}}},{t});\n      tl.to("#flash",{{opacity:0,duration:{dd},ease:"power2.out"}},{t});\n' for t,o,dd in [(0.95,.55,.3),(1.68+0.32,.35,.25),(3.0,.6,.35),(29.55,.5,.3),(33.0,.7,.6)]) + """      // inundacao dourada (19.0)
      tl.fromTo("#flood",{clipPath:"circle(0% at 50% 60%)"},{clipPath:"circle(120% at 50% 60%)",duration:.4,ease:"power3.in"},18.62);
      tl.to("#flood",{clipPath:"circle(120% at 50% -80%)",yPercent:-100,duration:.45,ease:"power3.inOut"},19.05);
      tl.set("#flood",{yPercent:0,clipPath:"circle(0% at 50% 60%)"},19.6);
      // fatias (26.0)
      tl.set("#s1",{x:-1100},0);tl.set("#s2",{x:1100},0);tl.set("#s3",{x:-1100},0);
      tl.to("#s1",{x:0,duration:.3,ease:"power3.in"},25.68);
      tl.to("#s2",{x:0,duration:.3,ease:"power3.in"},25.72);
      tl.to("#s3",{x:0,duration:.3,ease:"power3.in"},25.76);
      tl.to("#s1",{x:1100,duration:.32,ease:"power3.out"},26.02);
      tl.to("#s2",{x:-1100,duration:.32,ease:"power3.out"},26.06);
      tl.to("#s3",{x:1100,duration:.32,ease:"power3.out"},26.10);
""" + grain + """      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{P}/index.html","w").write(idx)
print("ok", [(c,a,b) for c,a,b in S])
