# Reel EC 143, versao "janela e fio dourado". Uso: gen3.py proj cortes.json words.json logo.json
import sys,json,re,random,html,math
P=sys.argv[1];F=json.load(open(sys.argv[2]));WD=json.load(open(sys.argv[3]));LG=json.load(open(sys.argv[4]))
DUR=98.0;INK="#1D1A14";OURO="#A8781C";G2="#D9A63A";CREME="#F1EADC";esc=html.escape
def mp(t):
    o=0
    for a,b in F:
        if t<a/30:return o/30
        if t<=b/30:return (o+t*30-a)/30
        o+=b-a
    return o/30
WORDS=[(w,round(mp(s),3),round(mp(e),3)) for w,s,e in WD]
H=[];J=[]            # html das cenas, js
def js(x):J.append("  "+x)
def ft(sel,t,d,fr,to,ease="power3.out",**k):
    e=''.join(f',{a}:{v}' for a,v in k.items());js(f'tl.fromTo("{sel}",{{{fr}}},{{{to},duration:{d},ease:"{ease}"{e}}},{t:.3f});')
def to(sel,t,d,pr,ease="power3.out"):js(f'tl.to("{sel}",{{{pr},duration:{d},ease:"{ease}"}},{t:.3f});')
def up(sel,t,d=.7,y=36,st=0):ft(sel,t,d,f'opacity:0,y:{y}','opacity:1,y:0',"expo.out",stagger=st)
def mask_up(sel,t,d=.8,st=.05):ft(sel,t,d,'yPercent:125','yPercent:0',"expo.out",stagger=st)
def draw(sel,t,d,ease="power2.inOut"):ft(sel,t,d,'strokeDashoffset:100.5','strokeDashoffset:0',ease)
def sc(i,a,b,body,exit_="y:-46",ed=.34):
    if i in("s4","s9","s12","s15"):body=f'<div class="ab" style="top:60px;width:1080px">{body}</div>'
    H.append(f'<div class="sc" id="{i}">{body}</div>')
    js(f'gsap.set("#{i}",{{autoAlpha:0}});tl.set("#{i}",{{autoAlpha:1}},{a});')
    if exit_: js(f'tl.to("#{i}",{{{exit_},opacity:0,duration:{ed},ease:"power2.in"}},{b-ed:.3f});')
    js(f'tl.set("#{i}",{{autoAlpha:0}},{b});')
def M(txt,cls,sty=""):return f'<span class="mk"><span class="{cls}" style="display:inline-block;{sty}">{txt}</span></span>'
def svg(x,y,w,h,inner,cls="",sw=3,extra=""):return f'<svg class="ab {cls}" {extra} style="left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
def pth(d,i,col=G2,sw=5,extra=""):return f'<path id="{i}" d="{d}" pathLength="100" stroke-dasharray="100 200" stroke-dashoffset="100.5" stroke="{col}" stroke-width="{sw}" {extra}/>'
def pess(x,y,s=1,fill="none",st=INK,sw=3,i="",cls="ps"):return f'<g class="{cls}" transform="translate({x} {y}) scale({s})"><circle cx="0" cy="-34" r="19" fill="{fill}" stroke="{st}" stroke-width="{sw}"/><path d="M-36 34v-8a36 30 0 0 1 72 0v8z" fill="{fill}" stroke="{st}" stroke-width="{sw}"/></g>'
def predio(x,y,s=1,i=""):return f'<g id="{i}" transform="translate({x} {y}) scale({s})"><path d="M-80-30 0-78 80-30z" fill="{CREME}"/><path d="M-58-18V44M-20-18V44M20-18V44M58-18V44M-78 56H78M-90 72H90"/></g>'

# =============== JANELA ===============  (left,top,w,h,raio sup,raio inf,escala,olho x,olho y)
LAY={"FULL":(0,0,1080,1920,0,0,1,540,905),"LOW":(60,790,960,1070,56,56,.9,480,300),"TOP":(60,124,960,850,56,56,.9,480,385),
"SR":(500,150,520,1190,56,56,.88,260,520),"SL":(60,150,520,1190,56,56,.88,260,520),"ARCO":(43,225,994,1165,497,50,.95,497,600)}
def st(n,z=1):
    l,t,w,h,r1,r2,s,ex,ey=LAY[n];s*=z
    return f'x:{l},y:{t},width:{w},height:{h},borderTopLeftRadius:{r1},borderTopRightRadius:{r1},borderBottomLeftRadius:{r2},borderBottomRightRadius:{r2}',f'x:{ex-540*s:.2f},y:{ey-905*s:.2f},scale:{s:.4f}'
# (tempo, layout, zoom, duracao da passagem; 0 = corte seco)
SHOT=[(0,"LOW",1,0),(2.67,"SL",1,.62),(5.93,"FULL",1.02,.6),(7.27,"LOW",1,.6),(9.87,"LOW",1.13,0),(12.57,"LOW",1.02,0),
(13.8,"TOP",1,.62),(17.93,"LOW",1.06,.62),(21.8,"LOW",1.15,0),(22.6,"LOW",1,0),(25.06,"FULL",1.0,0),(26.43,"FULL",1.0,0),(27.72,"LOW",1,.6),(30.03,"LOW",1.12,0),
(33.07,"SR",1,.62),(35.13,"SR",1.1,0),(36.63,"FULL",1.12,0),(37.7,"TOP",1,.6),(42.37,"TOP",1.1,0),(43.27,"TOP",1.2,0),
(44.2,"FULL",1.04,.6),(46.17,"SR",1,.62),(51.63,"SL",1,.7),(57.5,"SR",1.05,.7),(61.0,"SR",1.14,0),(63.73,"TOP",1,.62),(66.97,"TOP",1.1,0),(69.73,"TOP",1.0,0),
(71.13,"LOW",1.04,.62),(71.77,"LOW",1.14,0),(74.23,"FULL",1.0,.6),(77.03,"FULL",1.1,0),(80.5,"TOP",1.02,.62),(84.0,"TOP",1.1,0),(86.8,"FULL",1.0,.55),(87.85,"ARCO",1,1.25)]
a,b=st(*SHOT[0][1:3]);js(f'gsap.set("#win",{{{a}}});gsap.set("#vi",{{{b},transformOrigin:"0 0"}});')
for k,(t,n,z,d) in enumerate(SHOT):
    if n!="ARCO": nx=SHOT[k+1][0]
    a,b=st(n,z)
    if k and d==0: js(f'tl.set("#win",{{{a}}},{t});tl.set("#vi",{{{b}}},{t});')
    elif k:
        e="sine.inOut" if n=="ARCO" else "expo.inOut";t0=t if n=="ARCO" else t-d*.45
        js(f'tl.to("#win",{{{a},duration:{d},ease:"{e}"}},{t0:.3f});tl.to("#vi",{{{b},duration:{d},ease:"{e}"}},{t0:.3f});')
    if n!="ARCO":   # deriva lenta de camera
        t1=t+d*.55+.01 if k and d else t+.001;nd=SHOT[k+1][3];t2=nx-(nd*.45 if SHOT[k+1][1]!="ARCO" else 0)-.01
        js(f'tl.to("#vi",{{{st(n,z*1.025)[1]},duration:{t2-t1:.3f},ease:"none"}},{t1:.3f});')

# =============== CENAS ===============
random.seed(4)
# 1 gancho: a previsao de pagamento gira e apaga
N=20;D=[f"{random.randint(1,28):02d}/{random.randint(1,12):02d}/20{random.randint(27,49)}" for _ in range(N)]
cr=[]
for cx,cy,r0,k in ((112,470,62,.4),(968,250,74,.1),(905,486,46,.7)):
    for q in range(6):
        g=q*math.pi/3+k;c,s=math.cos(g),math.sin(g);d=f"M{cx} {cy}L{cx+c*r0:.0f} {cy+s*r0:.0f}"
        for f in (.45,.72):
            for u in (.8,-.8):d+=f"M{cx+c*r0*f:.0f} {cy+s*r0*f:.0f}L{cx+c*r0*f+math.cos(g+u)*r0*.27:.0f} {cy+s*r0*f+math.sin(g+u)*r0*.27:.0f}"
        cr.append(f'<path class="cr" d="{d}" pathLength="100" stroke-dasharray="100 200" stroke-dashoffset="100.5" stroke="#9FB1AE" stroke-width="3.5"/>')
sc("s1",0,2.62,svg(0,0,1080,760,"".join(cr))+f'''<div class="lb ce" id="h0" style="top:176px">O seu precatório pode ser</div>
<div class="ti ce" style="top:236px;font-size:206px">{"".join(M(c,"cg") for c in "congelado")}</div>
<div class="ab" id="fld" style="left:150px;top:530px;width:780px;height:176px;border-radius:28px;background:#FFFDF7;border:2.5px solid {INK};box-shadow:0 18px 44px rgba(70,50,10,.16)">
<div class="ab" style="left:36px;top:24px;font:600 28px Inter;color:{OURO};letter-spacing:.06em">Previsão de pagamento</div>
{"".join(f'<div class="ab dt" id="d{i}" style="left:36px;top:64px">{x}</div>' for i,x in enumerate(D))}<div class="ab dt" id="dx" style="left:36px;top:64px;color:#B9AE97">__ /__ /____</div>
<div class="ab it" id="sp" style="left:auto;right:36px;top:70px;font-size:66px;color:{OURO}">sem prazo</div></div>''',exit_="x:-1080",ed=.42)
js('gsap.set(".dt,#sp",{opacity:0});gsap.set("#d0",{opacity:1});')
for i in range(1,N):
    t=i*1.80/N;js(f'tl.set("#d{i-1}",{{opacity:0}},{t:.3f});tl.set("#d{i}",{{opacity:1}},{t:.3f});')
js(f'tl.set("#d{N-1}",{{opacity:0}},1.8);tl.set("#dx",{{opacity:1}},1.8);')
js('gsap.set("#h0",{opacity:1});');ft("#s1 .ti",0,.9,"scale:1.05","scale:1","power3.out");to(".cg",1.33,.12,'y:-14,stagger:.012',"power2.out");to(".cg",1.5,.25,'y:0,color:"#7E908D",stagger:.012',"power2.in");draw(".cr",1.38,.7,"power2.out");up("#sp",1.86,.45,18)
# 2 quem deve = quem decide: duas figuras viram uma
sc("s2",2.5,5.9,svg(620,150,400,1190,f'<g id="p1">{pess(200,300,1.9,"#FFFDF7")}</g><g id="p2">{pess(200,760,1.9,"#FFFDF7")}</g>'+pth("M40 560H360M80 560V690M320 560V690","tb",G2,7))+
f'<div class="ab lb" id="q1" style="left:620px;width:400px;top:560px;text-align:center">Quem deve</div><div class="ab lb" id="q2" style="left:620px;width:400px;top:1020px;text-align:center">Quem decide</div><div class="ab it" id="q3" style="left:600px;width:440px;top:930px;font-size:68px;line-height:1.08;text-align:center;color:{OURO}">sentam na<br>mesma mesa</div>',exit_="x:300")
js('gsap.set("#q3",{opacity:0});');ft("#p1",2.85,.6,"opacity:0,y:-80","opacity:1,y:0","expo.out");up("#q1",3.0,.5,20);ft("#p2",3.5,.6,"opacity:0,y:80","opacity:1,y:0","expo.out");up("#q2",3.65,.5,20)
to("#p2",4.25,.75,"y:-345,x:82","expo.inOut");to("#p1",4.25,.75,"x:-82,y:115","expo.inOut");to("#q1",4.2,.3,"opacity:0");to("#q2",4.2,.3,"opacity:0");draw("#tb",4.5,.7);up("#q3",4.8,.6,24)
# 3 documento com marca-texto e carimbo
def folha(pid,x,y,w,h,inner):return f'<div class="ab fo" id="{pid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{inner}</div>'
def linhas(y0,n,w,cls):return "".join(f'<div class="ab {cls}" style="left:56px;top:{y0+i*30}px;width:{w*(.62 if i==n-1 else 1)*(1-.05*(i%2)):.0f}px;height:8px;border-radius:4px;background:#DDD3BE;transform-origin:0 50%"></div>' for i in range(n))
ck=lambda i,y,t:f'<div class="ab" id="ck{i}" style="left:56px;top:{y}px;display:flex;gap:18px;align-items:center;font:600 36px Inter;color:{INK};white-space:nowrap"><svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="{OURO}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.800l5 5L20 6.500" id="cp{i}" pathLength="100" stroke-dasharray="100 200" stroke-dashoffset="100.5"/></svg>{t}</div>'
sc("s3",7.05,13.72,'<div class="ab" style="perspective:1600px;width:1080px;height:790px">'+folha("fo1",130,150,820,590,f'''<div class="ab ti" style="left:56px;top:38px;font-size:88px" id="pt">Precatório</div>
<div class="ab" style="left:56px;top:158px;width:700px;height:2.5px;background:{INK};transform-origin:0 50%" id="phr"></div>
<div class="ab" id="mt" style="left:46px;top:196px;width:720px;height:66px;background:#F2D58B;border-radius:6px;transform-origin:0 50%"></div>
<div class="ab it" id="ptx" style="left:56px;top:196px;font-size:49px;color:{INK}">o dinheiro que o governo te deve</div>{linhas(300,2,700,"l3")}{ck(1,390,"Vitória na Justiça")}{ck(2,462,"Processo encerrado")}
<div class="ab" id="car" style="left:500px;top:404px;width:284px;height:118px;border:6px solid {OURO};border-radius:16px;display:flex;align-items:center;justify-content:center;text-align:center;font:800 32px/1.1 Inter;letter-spacing:.03em;color:{OURO}">SEM MAIS<br>RECURSO</div>''')+'</div>',exit_="y:900,rotation:8",ed=.5)
ft("#fo1",7.1,.95,"y:700,rotationX:48,rotation:-5","y:0,rotationX:0,rotation:-1.2","expo.out");mask=0;up("#pt",7.35,.5,20);ft("#phr",7.6,.7,"scaleX:0","scaleX:1","expo.out");up("#ptx",8.23,.5,14);ft("#mt",8.37,1.05,"scaleX:0","scaleX:1","power2.inOut");ft(".l3",9.3,.5,"scaleX:0","scaleX:1","power2.out",stagger=.1)
up("#ck1",10.5,.45,14);draw("#cp1",10.7,.35);up("#ck2",11.6,.45,14);draw("#cp2",11.99,.35);js('gsap.set("#car",{opacity:0});');ft("#car",12.72,.26,"opacity:0,scale:2.1,rotation:-2","opacity:1,scale:1,rotation:-9","power4.in");to("#fo1",12.98,.08,"y:9","power2.out");to("#fo1",13.06,.4,"y:0","elastic.out(1,.5)")
# 4 a camera percorre a fila ate voce
n=22;gx=128;X0=520
fila="".join(pess(X0+i*gx,214,1,"#FFFDF7",INK,3) for i in range(n));vx=X0+n*gx+20
sc("s4",13.65,17.9,f'<div class="ab" id="tr" style="left:0;top:940px;width:{vx+700}px;height:420px">'+svg(0,0,vx+700,420,f'<path d="M0 276H{vx+600}" stroke="{G2}" stroke-width="6"/>{fila}<g id="vc">{pess(vx,214,1.35,G2,INK,3)}</g>')+
f'<div class="ab" id="orc" style="left:90px;top:44px;width:310px;height:206px;background:#FFFDF7;border:2.5px solid {INK};border-radius:22px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px"><div class="lb" style="font-size:24px;color:{OURO}">Valor no</div><div class="ti" style="font-size:54px">orçamento</div></div>'
+f'<div class="ab" id="vt" style="left:{vx-110}px;top:20px;width:220px;text-align:center"><span class="tag">você</span></div><div class="ab it" id="vf" style="left:{vx-660}px;width:1320px;top:304px;text-align:center;font-size:56px;color:{OURO}">no fim da fila</div></div>',exit_="y:120")
up("#orc",13.95,.6,40);ft("#tr",15.05,1.75,"x:0",f"x:{540-vx}","power3.inOut");ft("#vt",16.35,.5,"opacity:0,y:-30","opacity:1,y:0","back.out(1.6)");up("#vf",16.75,.5,18);to("#tr",17.0,.7,f"x:{540-vx-16}","sine.inOut")
# 5 geracoes: a moeda desce de voce aos filhos e netos
def bz(p,t):return tuple((1-t)**3*p[0][i]+3*(1-t)**2*t*p[1][i]+3*(1-t)*t*t*p[2][i]+t**3*p[3][i] for i in(0,1))
A1=[(230,330),(230,480),(380,440),(540,440)];A2=[(540,440),(700,440),(850,440),(850,590)]
dd=lambda p:f"M{p[0][0]} {p[0][1]}C"+" ".join(f"{x} {y}" for x,y in p[1:])
nd=lambda i,x,y:f'<g id="gn{i}"><circle cx="{x}" cy="{y}" r="86" fill="#FFFDF7"/>{pess(x,y+8,1.12,"none",INK,3)}</g>'
sc("s5",17.75,22.58,svg(0,0,1080,790,f'<path d="{dd(A1)}{dd(A2)[0:0]}" stroke="#DCCFAF" stroke-width="5" stroke-dasharray="2 14"/><path d="{dd(A2)}" stroke="#DCCFAF" stroke-width="5" stroke-dasharray="2 14"/>'+pth(dd(A1),"ga",G2,7)+pth(dd(A2),"gb",G2,7)+nd(1,230,300)+nd(2,540,440)+nd(3,850,590)+f'<g id="mo"><circle r="38" fill="{G2}" stroke="{INK}" stroke-width="3"/><path d="M-15-17A24 24 0 0 0-15 17M15-17A24 24 0 0 1 15 17" stroke="#7A5510"/></g>')+
f'<div class="ab it gl" id="gl1" style="left:340px;top:226px">você</div><div class="ab it gl" id="gl2" style="left:372px;top:536px">seus filhos</div><div class="ab it gl" id="gl3" style="left:390px;top:648px">seus netos</div>',exit_="y:-60",ed=.2)
P5=lambda p,x:(p[0]+0,p[1]+0)
js('gsap.set("#mo",{x:230,y:190,scale:0,transformOrigin:"50% 50%"});');ft("#gn1",17.95,.55,"opacity:0,scale:.6,transformOrigin:'50% 50%'","opacity:1,scale:1","back.out(1.5)");up("#gl1",18.15,.5,16);to("#mo",19.3,.35,"scale:1","back.out(1.8)")
def viaja(p,t0,d,yo=-116):
    k=16
    for i in range(1,k+1):
        u=i/k;x,y=bz(p,u);js(f'tl.to("#mo",{{x:{x:.1f},y:{y+yo+(0 if i<k else 0):.1f},duration:{d/k:.4f},ease:"none"}},{t0+d*(i-1)/k:.4f});')
js('tl.to("#mo",{y:214,duration:.12,ease:"power1.in"},19.65);')
viaja(A1,19.77,.75);draw("#ga",19.77,.75,"none");ft("#gn2",20.25,.5,"opacity:0,scale:.6,transformOrigin:'50% 50%'","opacity:1,scale:1","back.out(1.5)");up("#gl2",20.4,.5,16);to("#gn1,#gl1",20.5,.4,"opacity:.28")
viaja(A2,21.15,.8);draw("#gb",21.15,.8,"none");ft("#gn3",21.8,.45,"opacity:0,scale:.6,transformOrigin:'50% 50%'","opacity:1,scale:1","back.out(1.5)");up("#gl3",21.9,.4,16);to("#gn2,#gl2",22.0,.3,"opacity:.28")
# 6 o numero 143 e uma janela: a camera atravessa o 4
H.append(f'''<svg class="ab" id="s6" style="z-index:5" width="1080" height="1920" viewBox="0 0 1080 1920"><defs><mask id="m143" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920"><rect width="1080" height="1920" fill="#fff"/><g id="n143"><text id="n1" x="196" y="1130" text-anchor="middle" class="nn">1</text><text id="n4" x="520" y="1130" text-anchor="middle" class="nn">4</text><text id="n3" x="866" y="1130" text-anchor="middle" class="nn">3</text></g></mask></defs><defs><radialGradient id="cgr" cx=".5" cy=".3" r="1" gradientTransform="translate(.5 .3) scale(.9 .6) translate(-.5 -.3)"><stop offset="0" stop-color="#F8F3E8"/><stop offset="1" stop-color="#EBE2CF"/></radialGradient></defs><g mask="url(#m143)"><rect width="1080" height="1920" fill="url(#cgr)"/></g></svg>
<div class="sc" id="s6b" style="z-index:6"><div class="lb ce" id="e1" style="top:220px">Agora, com a</div><div class="ti ce" style="top:280px;font-size:136px;line-height:1.08">{M("Emenda","e2")}<br>{M("Constitucional","e3")}</div>{svg(0,1190,1080,60,pth("M140 30C380 -10 640 60 940 22","el",G2,8))}</div>''')
js('gsap.set("#s6,#s6b",{autoAlpha:0});tl.set("#s6b",{autoAlpha:1},22.6);tl.set("#s6",{autoAlpha:1},25.06);tl.to("#win",{y:2000,duration:.4,ease:"power3.in"},24.65);')
up("#e1",22.62,.5,20);mask_up(".e2",23.4,.7);mask_up(".e3",23.85,.7)
for i,t in ((1,25.07),(4,25.17),(3,25.27)):ft(f"#n{i}",t,.75,"y:1400","y:0","expo.out")
draw("#el",25.45,.5);to("#s6b",25.95,.25,"opacity:0,y:-60","power2.in");js('gsap.set("#n143",{svgOrigin:"0 0"});')
js('tl.to("#n143",{scale:15,x:-8475,y:-14235,duration:.62,ease:"power3.in"},25.98);tl.set("#s6,#s6b",{autoAlpha:0},26.6);')
# 7 revisao: o mesmo documento volta e passa pela conferencia
sc("s7",27.6,33.05,'<div class="ab" style="perspective:1600px;width:1080px;height:790px">'+folha("fo2",130,150,820,590,f'<div class="ab ti" style="left:56px;top:38px;font-size:72px">Precatório</div><div class="ab" id="ped" style="left:auto;right:44px;top:56px"><span class="tag" style="font-size:28px;padding:12px 24px">governo pede revisão</span></div>{linhas(160,12,708,"l7")}<div class="ab" id="scn" style="left:0;top:0;width:820px;height:150px;background:linear-gradient(180deg,rgba(226,177,70,0),rgba(226,177,70,.42));border-bottom:6px solid {G2}"></div>')+f'<div class="ab" id="inc" style="left:80px;top:318px;width:920px;height:262px;background:{INK};border-radius:30px;box-shadow:0 34px 70px rgba(50,35,5,.35)"><div class="ab lb" id="i0" style="left:56px;top:40px;color:{G2}">Revisão chamada</div><div class="ab ti" style="left:54px;top:86px;font-size:76px;line-height:1.04;color:{CREME}">{M("Incidente de","i1")}<br>{M("conformidade","i2")}</div></div></div>')
ft("#fo2",27.65,.9,"x:900,rotationY:-50","x:0,rotationY:0","expo.out");up("#ped",28.37,.5,-20);js('gsap.set("#scn",{opacity:0});');ft("#scn",29.1,1.5,"opacity:1,y:-150","y:440,opacity:1","sine.inOut");to("#scn",30.55,.2,"opacity:0")
ft("#inc",30.35,.75,"opacity:0,y:240,rotationX:-55","opacity:1,y:0,rotationX:0","expo.out");up("#i0",30.6,.4,14);mask_up(".i1",30.81,.7);mask_up(".i2",32.05,.7);to("#fo2",30.4,.6,"scale:.94,opacity:.45")
# 8 o repasse para no registro
co=lambda y,c:f'<circle class="{c}" cx="200" cy="{y}" r="30" fill="{G2}" stroke="{INK}" stroke-width="3"/>'
sc("s8",32.9,36.62,svg(60,150,400,1190,f'<defs><clipPath id="kp1"><rect x="150" y="300" width="100" height="294.5"/></clipPath><clipPath id="kp2"><rect x="150" y="594" width="100" height="340"/></clipPath></defs>'+predio(200,150,1.35,"pr8")+f'<path d="M150 290V940M250 290V940" id="cano"/><g clip-path="url(#kp1)"><g id="f1">{"".join(co(270-i*98,"m") for i in range(-3,7))}</g></g><g clip-path="url(#kp2)"><g id="f2">{"".join(co(270-i*98,"m") for i in range(-7,7))}</g></g><g id="vv"><rect x="96" y="572" width="208" height="44" rx="12" fill="{INK}"/></g><g id="pv">{pess(200,1040,1.55,"#FFFDF7")}</g>')+
f'<div class="ab" id="sus" style="left:44px;top:830px;width:432px;text-align:center"><span class="car2">SUSPENSO</span></div><div class="ab it" id="vo8" style="left:60px;width:400px;top:1256px;text-align:center;font-size:52px">você</div>',exit_=None)
up("#s8 svg",32.95,.6,60);js(f'tl.fromTo("#f1",{{y:0}},{{y:392,duration:2.62,ease:"none"}},33.1);tl.fromTo("#f2",{{y:0}},{{y:392,duration:2.62,ease:"none"}},33.1);tl.to("#f2",{{y:1500,duration:.8,ease:"power1.in"}},35.72);tl.to("#f1",{{y:405,duration:.2,ease:"power2.out"}},35.72);')
js('gsap.set("#vv",{x:-300,opacity:0});');to("#vv",35.55,.2,"x:0,opacity:1","power4.in");js('gsap.set("#sus",{opacity:0});');ft("#sus",35.95,.25,"opacity:0,scale:1.9,rotation:0","opacity:1,scale:1,rotation:-7","power4.in");to("#pv,#vo8",36.0,.4,"opacity:.4")
# 9 regua sem fim
tk="".join(f'<path d="M{i*46} 0V{84 if i%12==0 else 44 if i%6==0 else 26}" stroke="{INK}" stroke-width="{5 if i%12==0 else 3}"/>' for i in range(0,190))
sc("s9",37.55,44.15,f'<div class="lb ce" id="r0" style="top:950px">Prazo máximo da suspensão</div><div class="ab" id="rg" style="left:0;top:1010px">{svg(0,0,8800,100,tk)}</div>{svg(520,996,40,120,f"<path d=\'M20 0V112\' stroke=\'{G2}\' stroke-width=\'9\'/>","","3",chr(105)+"d=\'ag\'")}<div class="ce it" id="r1" style="top:1150px;font-size:96px;color:{OURO}">a emenda não diz</div>'
+"".join(f'<div class="ce ti" id="r{i}" style="top:1138px;font-size:{f}px;line-height:1.1">{M(t,"rr"+str(i))}</div>' for i,t,f in ((2,"1 ano?",190),(3,"2 anos?",190),(4,"ninguém sabe",150))),exit_="y:140")
up("#r0",37.75,.5,16);ft("#rg",37.6,3.9,"x:540","x:-900","sine.inOut");to("#rg",41.5,2.65,"x:-7600","power2.in")
js('gsap.set("#r1",{opacity:0});');ft("#r1",38.3,.7,"opacity:0,y:30","opacity:1,y:0","expo.out");to("#r1",41.35,.25,"opacity:0,y:-30","power2.in")
for i,t,e in ((2,41.7,42.3),(3,42.38,43.16),(4,43.24,None)):
    js(f'gsap.set(".rr{i}",{{yPercent:125}});tl.to(".rr{i}",{{yPercent:0,duration:.5,ease:"expo.out"}},{t});')
    if e:js(f'tl.to(".rr{i}",{{yPercent:-125,duration:.22,ease:"power3.in"}},{e});')
# 10 guarde tres datas (tela cheia): tres folhinhas
mini=lambda i:f'<div class="ab mn" id="mn{i}" style="left:{150+i*270}px;top:236px"><div class="cb"></div><div class="ti" style="font-size:120px;text-align:center;margin-top:22px">{i+1}</div></div>'
H.append(f'<div class="sc" id="s10" style="z-index:5">{mini(0)}{mini(1)}{mini(2)}</div>');js('gsap.set("#s10",{autoAlpha:0});tl.set("#s10",{autoAlpha:1},44.6);tl.set("#s10",{autoAlpha:0},46.2);')
for i in range(3):ft(f"#mn{i}",44.8+i*.22,.7,"opacity:0,y:-160,rotation:"+str((-14,8,16)[i]),"opacity:1,y:0,rotation:"+str((-4,0,4)[i]),"back.out(1.4)")
to(".mn",45.85,.32,"y:-260,opacity:0,stagger:.03","power2.in")
# 11 calendarios
cal=lambda i,x,y,m,d,s=1:f'<div class="ab" style="left:{x}px;top:{y}px;perspective:1100px"><div class="cal" id="{i}" style="transform-origin:50% 0"><div class="cb">{m}</div><div class="ti cd">{d}</div></div></div>'
pas=lambda k:"".join(f'<i style="width:{74 if j==k else 26}px;background:{OURO if j==k else "#D3C6A6"}"></i>' for j in range(3))
def bl(x,y,i,big,rest):return f'<div class="ab" id="{i}" style="left:{x}px;top:{y}px;width:400px"><div class="ti" style="font-size:74px;line-height:1.02;color:{OURO}">{big}</div><div style="font:500 40px/1.28 Inter;margin-top:16px;color:{INK}">{rest}</div></div>'
sc("s11a",46.0,51.6,f'<div class="ab pas" style="left:60px;top:160px">{pas(0)}</div><div class="ab lb" id="k0" style="left:60px;top:206px">Pedido até</div>'+cal("k1",60,270,"dezembro","31")+svg(60,690,380,60,pth("M4 34C120 0 250 58 376 22","k2",G2,7))+bl(60,790,"k3","Impede","o precatório de entrar na fila"),exit_="x:-520",ed=.4)
up("#k0",46.6,.5,16);ft("#k1",47.05,.85,"rotationX:-105,opacity:0","rotationX:0,opacity:1","back.out(1.3)");draw("#k2",48.4,.6);up("#k3",49.31,.6,30)
sc("s11b",51.45,57.48,f'<div class="ab pas" style="left:620px;top:160px">{pas(1)}</div><div class="ab lb" id="j0" style="left:620px;top:206px">Pedido entre</div><div class="ab" style="left:620px;top:262px;transform:scale(.72);transform-origin:0 0">{cal("j1",0,0,"dezembro","31")}</div><div class="ab" style="left:746px;top:580px;transform:scale(.72);transform-origin:0 0">{cal("j2",0,0,"fevereiro","1º")}</div>'+svg(620,560,400,330,pth("M50 22C20 120 40 190 108 196","j3",G2,8)+pth("M84 172L110 196L84 220","j4",G2,8))+bl(620,930,"j5","Suspende","quem já estava<br>na fila"),exit_="x:520",ed=.4)
up("#j0",51.7,.5,16);ft("#j1",51.95,.8,"rotationX:-105,opacity:0","rotationX:0,opacity:1","back.out(1.3)");draw("#j3",53.0,.5);draw("#j4",53.4,.2);ft("#j2",53.5,.8,"rotationX:-105,opacity:0","rotationX:0,opacity:1","back.out(1.3)");up("#j5",54.91,.6,30)
sc("s11c",57.35,63.7,f'<div class="ab pas" style="left:60px;top:160px">{pas(2)}</div><div class="ab" id="u0">{svg(60,220,400,240,predio(200,130,1.4))}</div>'+bl(60,480,"u1","União","já pode travar precatórios antigos")+f'<div class="ab" style="left:60px;top:800px;perspective:1100px"><div class="fo" id="u2" style="position:relative;width:380px;height:420px;border-radius:18px"><div class="ab lb" style="left:32px;top:26px;font-size:28px;color:{OURO}">Logo depois da</div><div class="ab ti" style="left:32px;top:66px;font-size:64px">publicação</div>{"".join(f"<div class=\'ab u3\' style=\'left:{32+(i%2)*164}px;top:{172+(i//2)*32}px;width:{148 if i<10 else 100}px;height:8px;border-radius:4px;background:#DDD3BE;transform-origin:0 50%\'></div>" for i in range(12))}</div></div>',exit_="y:-60")
up("#u0",57.6,.6,40);up("#u1",58.12,.6,30);ft("#u2",61.0,.85,"opacity:0,y:200,rotationX:-50","opacity:1,y:0,rotationX:0","expo.out");ft(".u3",61.6,.5,"scaleX:0","scaleX:1","power2.out",stagger=.05)
# 12 mapa de linha: OAB, STF, sem parar na decisao rapida, julgamento final
sc("s12",63.6,71.14,svg(0,920,1080,440,f'<path d="M150 150H400C500 150 480 290 580 290H930" stroke="#DCCFAF" stroke-width="14"/>'+pth("M150 150H400C500 150 480 290 580 290H930","mt1",G2,14)+f'<path id="dsv" d="M400 150C500 150 520 90 610 90H700" stroke="#CFC2A2" stroke-width="8" stroke-dasharray="4 20"/>'+"".join(f'<circle class="es" id="es{i}" cx="{x}" cy="{y}" r="27" fill="#FFFDF7" stroke="{INK}" stroke-width="7"/>' for i,x,y in((1,150,150),(2,400,150),(3,930,290)))+f'<circle id="es4" cx="716" cy="90" r="20" fill="{CREME}" stroke="#B9AE97" stroke-width="5"/><circle id="tm" r="15" cx="0" cy="0" fill="{INK}" stroke="none"/>')+
f'<div class="ab ti et" id="t1" style="left:50px;width:200px;top:968px;font-size:64px">OAB</div><div class="ab ti et" id="t2" style="left:300px;width:200px;top:968px;font-size:64px">STF</div><div class="ab ti et" id="t3" style="left:590px;width:440px;top:1252px;font-size:62px">Julgamento final</div><div class="ab" id="t4" style="left:756px;top:986px;font:600 32px Inter;color:#6F654F"><span style="position:relative;white-space:nowrap">decisão rápida<i id="t5" style="position:absolute;left:-6px;right:-6px;top:52%;height:5px;border-radius:3px;background:{OURO};transform-origin:0 50%"></i></span></div>',exit_="x:1080",ed=.28)
js('gsap.set("#mt1",{strokeDashoffset:100.5});gsap.set("#tm",{x:150,y:150,scale:0});');
for i,t in((1,63.8),(2,65.35),(3,68.95)):ft(f"#es{i}",t,.45,"scale:0,transformOrigin:'50% 50%'","scale:1","back.out(1.9)");up(f"#t{i}",t+.08,.5,16)
to("#tm",64.0,.3,"scale:1");to("#mt1",64.7,.8,"strokeDashoffset:71.5","power2.inOut");to("#tm",64.7,.8,"x:400","power2.inOut")
L1=250;pp=[(400,150),(500,150),(480,290),(580,290)]
for i in range(1,13):
    x,y=bz(pp,i/12);js(f'tl.to("#tm",{{x:{x:.1f},y:{y:.1f},duration:.055,ease:"none"}},{67.75+(i-1)*.055:.3f});')
to("#tm",68.41,.6,"x:930","power2.out");to("#mt1",67.75,.66,"strokeDashoffset:41","none");to("#mt1",68.41,.6,"strokeDashoffset:0","power2.out")
ft("#dsv,#es4",69.75,.4,"opacity:0","opacity:1");up("#t4",69.85,.4,12);ft("#t5",70.3,.35,"scaleX:0","scaleX:1","power3.inOut")
# 13 a chave liga e a tela inteira vira ouro
sc("s13",70.95,74.15,f'<div class="ab" id="ond" style="left:540px;top:640px;width:0;height:0"><div style="position:absolute;left:-1500px;top:-1500px;width:3000px;height:3000px;border-radius:50%;background:radial-gradient(circle,#E9BE59,#D9A63A 60%)" id="onda"></div></div><div class="lb ce" id="v0" style="top:180px">A regra já está</div><div class="ti ce" style="top:232px;font-size:222px">{"".join(M(c,"vl") for c in "valendo")}</div><div class="ab" id="chv" style="left:290px;top:534px;width:500px;height:200px;border-radius:100px;background:#D8CCB2;border:4px solid {INK};box-shadow:0 20px 40px rgba(60,40,0,.2)"><div class="ab" id="chb" style="left:14px;top:13px;width:166px;height:166px;border-radius:50%;background:#FFFDF7;border:4px solid {INK}"></div><div class="ab it" id="hj" style="left:58px;top:32px;font-size:104px;color:{CREME}">hoje</div></div>',exit_="y:-80")
js('gsap.set("#onda",{scale:0});gsap.set("#hj",{opacity:0});');up("#v0",71.85,.5,16);up("#chv",71.2,.7,80);to("#chb",72.62,.3,"x:298","power3.inOut");to("#chv",72.72,.2,f'backgroundColor:"{INK}"');to("#onda",72.78,.75,"scale:1","power2.inOut");mask_up(".vl",72.72,.7,.03);ft("#hj",73.4,.45,"opacity:0,x:-24","opacity:1,x:0")
# 14 salvar e enviar (tela cheia)
H.append(f'<div class="sc" id="s14" style="z-index:5"><div class="ab pc" id="b1" style="left:80px;top:220px">{svg(58,54,110,140,"<path d=\'M12 8h86a6 6 0 0 1 6 6v116L55 92 6 130V14a6 6 0 0 1 6-6z\' fill=\'none\'/><path id=\'bf\' d=\'M12 8h86a6 6 0 0 1 6 6v116L55 92 6 130V14a6 6 0 0 1 6-6z\' fill=\'#D9A63A\'/>","",5)}<div class="ab" style="left:204px;top:52px"><div class="ti" style="font-size:78px">Salve</div><div style="font:500 32px Inter;margin-top:12px;white-space:nowrap">para rever as datas</div></div></div>'
f'<div class="ab pc" id="b2" style="left:80px;top:220px">{svg(50,58,130,130,"<g id=\'avi\'><path d=\'M120 8 8 54l44 18 18 46z\' fill=\'#D9A63A\'/><path d=\'M120 8 52 72\'/></g>","",5)}<div class="ab" style="left:204px;top:52px"><div class="ti" style="font-size:78px">Envie</div><div style="font:500 32px Inter;margin-top:12px;white-space:nowrap">para quem espera um precatório</div></div></div></div>')
js('gsap.set("#s14",{autoAlpha:0});tl.set("#s14",{autoAlpha:1},74.2);tl.set("#s14",{autoAlpha:0},80.6);gsap.set("#bf",{scaleY:0,transformOrigin:"50% 100%"});gsap.set("#b2",{opacity:0});')
ft("#b1",74.45,.75,"opacity:0,y:-200","opacity:1,y:0","expo.out");to("#bf",74.95,.6,"scaleY:1","power2.inOut");to("#b1",76.85,.4,"x:-1100","power3.in");ft("#b2",77.05,.6,"opacity:1,x:1100","x:0,opacity:1","expo.out");to("#avi",79.55,.2,"x:-14,y:14","power2.out");to("#avi",79.75,.6,"x:900,y:-460","power3.in");to("#b2",80.1,.35,"opacity:0,y:-120","power2.in")
# 15 proposta com desconto a vista
sc("s15",80.35,86.72,f'<div class="lb ce" id="x0" style="top:936px">Quanto valeria receber</div><div class="ti ce" style="top:978px;font-size:122px;line-height:1.1">{M("antes,&nbsp;","xa")}{M("agora","xb",f"color:{OURO}")}</div><div class="ab" id="bar" style="left:90px;top:1140px;width:900px;height:112px"><div class="ab" id="ba" style="left:0;top:0;width:648px;height:112px;border-radius:24px 0 0 24px;background:{INK};color:{CREME};display:flex;align-items:center;justify-content:center;font:600 38px Inter">Você recebe agora</div><div class="ab" id="bb" style="left:648px;top:0;width:252px;height:112px;border-radius:0 24px 24px 0;background:{G2};display:flex;align-items:center;justify-content:center;font:700 36px Inter">Desconto</div></div><div class="ce" id="bn" style="top:1268px;font:500 26px Inter;color:#6F654F">desconto claro na proposta (imagem ilustrativa)</div>',exit_="y:120")
up("#x0",81.9,.5,16);mask_up(".xa",83.4,.6);mask_up(".xb",84.0,.6);ft("#bar",84.3,.7,"clipPath:'inset(0% 100% 0% 0% round 24px)'","clipPath:'inset(0% 0% 0% 0% round 24px)'","power3.inOut");to("#bb",85.1,.5,"x:16","back.out(2)");up("#bn",85.55,.5,12)
# 16 direct
H.append(f'<div class="sc" id="s16" style="z-index:5"><div class="ab" id="dm" style="left:130px;top:250px;width:820px;height:230px;border-radius:44px;background:{CREME};border:3px solid {G2};box-shadow:0 26px 60px rgba(0,0,0,.45);color:{INK}"><div class="ab" style="left:44px;top:34px;display:flex;gap:16px;align-items:center;font:600 30px Inter;color:{OURO}">Me chama no</div><div class="ab ti" style="left:42px;top:74px;font-size:124px;line-height:1">{M("Direct","dd")}</div><div class="ab" id="dg" style="left:auto;right:44px;top:54px">__IG__</div></div></div>')
js('gsap.set("#s16",{autoAlpha:0});tl.set("#s16",{autoAlpha:1},86.7);tl.set("#s16",{autoAlpha:0},88.7);');ft("#dm",86.85,.6,"opacity:0,y:60,scale:.92","opacity:1,y:0,scale:1","expo.out");mask_up(".dd",87.15,.6);ft("#dg",87.2,.5,"scale:0,rotation:-30","scale:1,rotation:0","back.out(1.7)");to("#dm",88.0,.55,"opacity:0,y:-60","sine.inOut")

# =============== FIO DOURADO nas passagens ===============
TH=[(2.67,"M-40 700C260 820 520 420 760 700S1000 1200 1140 1060"),(7.27,"M-40 1500C260 1300 460 700 700 760S980 860 1140 640"),(13.8,"M1140 760C820 600 700 1040 420 940S120 860 -40 1080"),
(17.93,"M-40 900C240 1100 520 640 760 800S1000 840 1140 660"),(33.07,"M1140 520C900 760 620 620 480 900S380 1300 -40 1360"),(37.7,"M-40 860C300 1000 640 760 1140 960"),(44.2,"M1140 940C760 800 460 1080 -40 860"),
(51.63,"M1140 640C820 860 560 420 300 740S60 1080 -40 1010"),(57.5,"M-40 640C260 860 520 420 780 740S1020 1080 1140 1010"),(63.73,"M-40 1000C300 820 620 1080 1140 880"),(71.13,"M1140 900C800 700 400 960 -40 780"),(80.5,"M-40 880C360 1040 700 800 1140 960")]
H.append(f'<svg class="ab" style="z-index:3" width="1080" height="1920" fill="none" stroke="{G2}" stroke-width="7" stroke-linecap="round">'+"".join(f'<path class="th" id="th{i}" d="{d}" pathLength="100" stroke-dasharray="46 300" stroke-dashoffset="47" opacity="0"/>' for i,(t,d) in enumerate(TH))+'</svg>')
for i,(t,d) in enumerate(TH):js(f'tl.set("#th{i}",{{opacity:1}},{t-.38:.3f});tl.fromTo("#th{i}",{{strokeDashoffset:47}},{{strokeDashoffset:-101,duration:.95,ease:"power2.inOut"}},{t-.38:.3f});tl.set("#th{i}",{{opacity:0}},{t+.58:.3f});')

# =============== LEGENDAS ===============
OFF=[(0,2.66),(9.80,13.75),(22.6,26.4),(41.6,44.15),(71.8,74.2),(86.75,99)];FN=set("o a os as um uma e é de da do na no que para com te se ao essa essas esse já vai seu está não mais 1º quem".split())
KEY=set("mesa decidir calma dinheiro governo orçamento fila filhos netos revisão incidente conformidade suspenso pior datas dezembro fevereiro impede suspende travar antigos oab stf final rápida salva manda desconto antes agora publicação".split())
nm=lambda w:re.sub(r"[^\w]","",w).lower();g=[];cur=[]
def flush():
    global cur
    if cur:g.append(cur)
    cur=[]
for w,s,e in WORDS:
    if any(a<=s<b for a,b in OFF):flush();continue
    if cur and (len(" ".join(c[0] for c in cur+[(w,)]))>24 or len(cur)>=5 or s-cur[-1][1]>1.3):
        tl_=[]
        while len(cur)>1 and nm(cur[-1][0]) in FN:tl_.insert(0,cur.pop())
        flush();cur=tl_
    cur.append((w,s,e))
    if w[-1] in ",.:?":flush()
flush();C=""
for i,x in enumerate(g):
    s=x[0][1]-.03;e=min(x[-1][2]+.22,g[i+1][0][1]-.05) if i+1<len(g) else x[-1][2]+.2
    C+=f'<div class="cpw" id="c{i}"><div class="cp">'+" ".join(f'<span class="c{i}w{k}"{" style=color:#EFC468" if nm(w) in KEY else ""}>{esc(w)}</span>' for k,(w,_,_) in enumerate(x))+'</div></div>'
    js(f'tl.set("#c{i}",{{autoAlpha:1}},{s:.3f});tl.fromTo("#c{i} .cp",{{scale:.94,y:8}},{{scale:1,y:0,duration:.2,ease:"power3.out"}},{s:.3f});tl.set("#c{i}",{{autoAlpha:0}},{e:.3f});')
    for k,(w,ws,_) in enumerate(x):
        if k:js(f'tl.fromTo(".c{i}w{k}",{{opacity:.42}},{{opacity:1,duration:.1}},{ws:.3f});')
H.append(f'<div class="ab" style="z-index:8;width:1080px;height:1920px">{C}</div>');js('gsap.set(".cpw",{autoAlpha:0});')

# =============== FECHAMENTO (mesma logo assinada, mesmos tempos) ===============
fz=open(sys.argv[5]).read();body=fz[fz.index('<div id="f-bg"'):fz.rindex('</div>\n  <script>')];ig=re.search(r'<svg width="68".*?</svg>',body,re.S).group(0)
bg,rest=body.split('</div>',1)
H.insert(0,bg+'</div>');H.append(f'<div class="ab" id="fin" style="z-index:9;width:1080px;height:1920px">{rest}</div>')
fj=fz[fz.index('tl.fromTo("#f-ln"'):fz.index('window.__timelines')]
fj=re.sub(r'\},([\d.]+)\);',lambda m:'},%.3f);'%(float(m.group(1))+87.85),fj)
fj=re.sub(r'tl\.fromTo\("#f-card".*?\n','tl.fromTo("#f-card",{opacity:0},{opacity:1,duration:.75,ease:"sine.inOut"},88.55);\n',fj)
js('gsap.set("#f-bg,#fin",{autoAlpha:0});tl.set("#f-bg,#fin",{autoAlpha:1},87.86);tl.set("#win",{autoAlpha:0},89.4);\n'+fj)
HT="\n".join(H).replace("__IG__",ig.replace('width="68" height="68"','width="122" height="122"').replace("igg","igh"))

CSS=f"""@font-face{{font-family:PF;src:url(assets/fonts/PlayfairDisplay.ttf);font-weight:400 900}}@font-face{{font-family:PlayR;src:url(assets/fonts/PlayfairDisplay.ttf);font-weight:400 900}}
@font-face{{font-family:PI;src:url(assets/fonts/PlayfairDisplay-Italic.ttf);font-weight:400 900;font-style:italic}}@font-face{{font-family:MontserratV;src:url(assets/fonts/Montserrat.ttf);font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:{CREME}}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;color:{INK};background:{CREME}}}
#cv{{position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 30%,#F8F3E8,#EBE2CF)}}
.ab{{position:absolute;left:0;top:0}}.sc{{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:2}}.ce{{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}}
#win{{position:absolute;left:0;top:0;overflow:hidden;z-index:4;box-shadow:0 30px 80px rgba(60,42,8,.28);background:#111}}#vi{{position:absolute;left:0;top:0;width:1080px;height:1920px}}#footage{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.ti{{font-family:PF;font-weight:700;letter-spacing:-.02em;line-height:1;white-space:nowrap;font-variant-numeric:lining-nums}}.it{{font-family:PI;font-style:italic;font-weight:600;line-height:1.05;white-space:nowrap;letter-spacing:-.01em}}
.lb{{font-family:Inter;font-weight:600;font-size:36px;letter-spacing:-.005em;white-space:nowrap}}.mk{{display:inline-block;overflow:hidden;vertical-align:top;padding:.06em .03em .2em;margin:-.06em -.03em -.2em}}
.dt{{font:700 76px Inter;letter-spacing:-.01em;font-variant-numeric:tabular-nums;white-space:nowrap}}.fo{{background:#FFFDF7;border-radius:26px;box-shadow:0 34px 80px rgba(70,50,10,.22),0 2px 0 #fff inset;overflow:hidden}}
.tag{{display:inline-block;background:{INK};color:{CREME};font:600 34px Inter;padding:14px 32px;border-radius:99px;white-space:nowrap}}.gl{{font-size:78px}}
.nn{{font-family:MontserratV;font-weight:900;font-size:560px;fill:#000}}.car2{{display:inline-block;background:{INK};color:{G2};font:800 60px Inter;letter-spacing:-.01em;padding:18px 34px;border-radius:18px}}
.mn{{width:240px;height:240px;background:{CREME};border-radius:26px;overflow:hidden;box-shadow:0 26px 60px rgba(0,0,0,.5)}}.cb{{height:52px;background:{G2};font:700 30px/52px Inter;text-align:center;color:{INK}}}
.cal{{width:380px;height:400px;background:#FFFDF7;border-radius:28px;overflow:hidden;box-shadow:0 30px 60px rgba(70,50,10,.24)}}.cal .cb{{height:92px;font:700 42px/92px Inter}}.cd{{font-size:250px;text-align:center;margin-top:6px}}
.pas{{display:flex;gap:10px}}.pas i{{height:10px;border-radius:5px;display:block}}.et{{text-align:center}}.pc{{width:920px;height:250px;border-radius:44px;background:{CREME};box-shadow:0 26px 60px rgba(0,0,0,.45)}}
.cpw{{position:absolute;left:0;top:1404px;width:1080px;text-align:center}}.cp{{display:inline-block;background:rgba(24,20,13,.93);color:#FBF6EA;font:700 50px/1.2 Inter;letter-spacing:-.015em;padding:17px 34px 19px;border-radius:24px;white-space:nowrap}}"""
nl="\n"
open(f"{P}/index.html","w").write(f"""<!doctype html>
<html lang="pt-BR" data-resolution="portrait"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/><script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
<div id="cv"></div>
<div id="win"><div id="vi"><video id="footage" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video></div></div>
{HT}
</div><script>
window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{nl.join(J)}
window.__timelines["main"]=tl;
</script></body></html>""")
print("cenas ok, legendas",len(g))
