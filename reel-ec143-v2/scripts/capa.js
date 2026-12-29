const {chromium}=require('playwright'),fs=require('fs'),D=__dirname;
const b64=(p,m)=>`data:${m};base64,`+fs.readFileSync(p).toString('base64');
function flake(cx,cy,r,k){let d='';for(let q=0;q<6;q++){const g=q*Math.PI/3+k,c=Math.cos(g),s=Math.sin(g);d+=`M${cx} ${cy}L${cx+c*r} ${cy+s*r}`;for(const f of[.45,.72])for(const u of[.8,-.8])d+=`M${cx+c*r*f} ${cy+s*r*f}L${cx+c*r*f+Math.cos(g+u)*r*.27} ${cy+s*r*f+Math.sin(g+u)*r*.27}`}return `<path d="${d}"/>`}
const F=D+'/../proj/assets/fonts/';
const html=(img,ox,oy,z)=>`<style>
@font-face{font-family:PF;src:url(${b64(F+'PlayfairDisplay.ttf','font/ttf')});font-weight:400 900}@font-face{font-family:PI;font-style:italic;src:url(${b64(F+'PlayfairDisplay-Italic.ttf','font/ttf')});font-weight:400 900}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;color:#1D1A14;background:radial-gradient(90% 60% at 50% 30%,#F8F3E8,#EBE2CF);font-family:Inter}
div,svg,img{position:absolute}.c{left:0;width:1080px;text-align:center;white-space:nowrap}</style>
<svg width="1080" height="1920" fill="none" stroke="#9FB1AE" stroke-width="4" stroke-linecap="round">${flake(104,604,64,.4)}${flake(985,352,76,.1)}</svg>
<svg width="1080" height="1920" fill="none" stroke="#D9A63A" stroke-width="8" stroke-linecap="round"><path d="M-20 900C40 820 60 770 160 760M1100 1010C1060 900 1040 800 940 756"/></svg>
<div class="c" style="top:276px;font-weight:700;font-size:62px;letter-spacing:-.02em">Seu precatório pode ser</div>
<div class="c" style="top:326px;font-family:PF;font-weight:800;font-size:216px;letter-spacing:-.025em;line-height:1.2">congelado</div>
<div style="left:140px;top:610px;width:800px;height:150px;border-radius:30px;background:#FFFDF7;border:3px solid #1D1A14;box-shadow:0 18px 44px rgba(70,50,10,.18)">
<div style="left:36px;top:20px;font-weight:600;font-size:30px;color:#A8781C;white-space:nowrap">Previsão de pagamento</div>
<div style="left:36px;top:58px;font-weight:700;font-size:58px;color:#B9AE97;white-space:nowrap">__ /__ /____</div>
<div style="right:36px;top:40px;font-family:PI;font-style:italic;font-weight:700;font-size:74px;line-height:1;color:#A8781C;white-space:nowrap">sem prazo</div></div>
<div style="left:60px;top:800px;width:960px;height:1060px;border-radius:56px;overflow:hidden;box-shadow:0 30px 80px rgba(60,42,8,.3)"><img src="${b64(D+'/'+img,'image/png')}" style="width:${1080*z}px;left:${ox}px;top:${oy}px"></div>
<div class="c" style="top:1520px"><span style="display:inline-block;background:#1D1A14;color:#F1EADC;font-weight:700;font-size:48px;letter-spacing:-.015em;padding:22px 44px;border-radius:26px">Emenda Constitucional <span style="color:#EFC468">143</span></span></div>`;
(async()=>{const b=await chromium.launch();for(const[n,i,x,y,z]of[['a','f2655.png',-14,-540,.92],['b','f1386.png',-14,-540,.92]]){const p=await b.newPage({viewport:{width:1080,height:1920}});await p.setContent(html(i,x,y,z));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:`${D}/capa_${n}.png`});}await b.close()})();
