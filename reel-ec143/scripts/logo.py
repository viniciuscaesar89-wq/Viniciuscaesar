# separa a logo em camadas transparentes, uma por traço, para a animação de assinatura
import cv2,numpy as np,json,base64,sys
im=cv2.imread(sys.argv[1]).astype(np.float32)
bg=np.median(im[770:820,300:780].reshape(-1,3),0);T=np.float32([72,64,0]);T=np.median(im[365:480,415:445][im[365:480,415:445][...,2]<30],0);G=np.median(im[466:474,590:600].reshape(-1,3),0);print(bg,T,G)
A=np.stack([T-bg,G-bg],1);P=np.linalg.pinv(A)
def unmix(y0,y1,x0,x1):
    a=np.einsum('ij,yxj->yxi',P,im[y0:y1,x0:x1]-bg);return [np.clip((a[...,k]-.1)/.8,0,1) for k in (0,1)]
X0,Y0,X1,Y1=250,235,800,580
t,g=unmix(Y0,Y1,X0,X1)
raw={'v1':[(94,452),(62,420),(70,375),(125,318),(250,250),(375,208),(470,183),(515,200),(520,250),(490,350),(430,500),(385,620),(352,715),(338,755)],
'v2':[(335,742),(352,722),(400,690),(500,580),(625,435),(750,290),(875,170),(1000,85),(1090,45),(1158,58)],
'c':[(983,386),(1010,390),(1080,340),(1130,270),(1130,220),(1075,205),(1000,222),(875,290),(760,420),(695,520),(678,620),(700,700),(750,742),(830,750),(930,730),(1060,670),(1200,580),(1312,490)],
'g':[(312,850),(430,770),(550,705),(680,652),(800,612),(950,580),(1145,570),(1230,570),(1345,556)]}
def cr(p):
    p=np.float32([(250+x/2.5-X0,230+y/2.5-Y0) for x,y in p]);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for u in np.linspace(0,1,14,endpoint=False):
            a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    o.append(p[-1]);return np.array(o)
L={k:cr(v) for k,v in raw.items()}
# completa o C no ponto em que o risco dourado passa por cima
f=np.zeros_like(t);seg=[p for p in L['c'] if 236<p[1]<272 and p[0]<300 and p[0]>255]
cv2.polylines(f,[np.int32(np.array(seg)*8)],False,1,14,cv2.LINE_AA,3)
t=np.maximum(t,f*(g>.02))
yy,xx=np.mgrid[0:t.shape[0],0:t.shape[1]]
ds={k:np.min([(xx-x)**2+(yy-y)**2 for x,y in L[k]],0) for k in('v1','v2','c')}
own=np.argmin(np.stack([ds['v1'],ds['v2'],ds['c']]),0)
def enc(a,col):
    o=np.dstack([np.full(a.shape,c) for c in col]+[a*255]).astype(np.uint8);return 'data:image/png;base64,'+base64.b64encode(cv2.imencode('.png',o)[1]).decode()
out={k:enc(t*(own==i),T) for i,k in enumerate(('v1','v2','c'))};out['g']=enc(g,G)
nt,ng=unmix(592,762,150,930);n=np.clip(nt+ng,0,1);w=(nt/np.maximum(nt+ng,1e-3))[...,None]
o=np.dstack([w*T+(1-w)*G,n*255]).astype(np.uint8);out['nome']='data:image/png;base64,'+base64.b64encode(cv2.imencode('.png',o[:95])[1]).decode();out['adv']='data:image/png;base64,'+base64.b64encode(cv2.imencode('.png',o[95:])[1]).decode()
out['path']={k:'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in v) for k,v in L.items()}
json.dump(out,open('logo.json','w'))
