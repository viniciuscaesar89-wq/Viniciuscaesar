import json,re,unicodedata
T=json.load(open('ctc.json'))
txt="""O seu precatório pode ser congelado sem prazo. E quem deve é quem senta na mesa que vai decidir. Deixa eu te explicar com calma. Precatório é o dinheiro que o governo te deve depois que você venceu na Justiça e o processo acabou, sem caber mais recurso. Aí o valor entra no orçamento e você espera na fila para poder receber. Tem gente que espera tanto que o dinheiro passa para os filhos e até para os netos. Agora, com a Emenda Constitucional 143, mesmo depois de tudo isso, o governo pode pedir uma revisão chamada incidente de conformidade. Enquanto essa revisão não termina, o pagamento fica suspenso. E o pior: a emenda não diz quanto tempo essa suspensão pode durar. Um ano, dois anos, ninguém sabe. Guarda essas três datas. Pedido feito até 31 de dezembro impede o precatório de entrar na fila. Entre 31 de dezembro e 1º de fevereiro, suspende quem já estava na fila. E a União já pode travar precatórios antigos logo depois da publicação da emenda. A OAB já foi ao STF contra isso, mas o caso vai direto para o julgamento final, sem decisão rápida. Ou seja, a regra já está valendo hoje. Salva esse vídeo para rever as datas e manda para quem você conhece que está esperando um precatório. E se você quiser saber quanto valeria receber o seu antes, agora, com desconto claro na proposta, me chama no Direct."""
SP={'143,':'cento e quarenta e tres','31':'trinta e um','1º':'primeiro','OAB':'oabe','STF':'stf'}
n=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower()) if c.isalnum())
B=[];ow=[]
W=txt.split()
for i,w in enumerate(W):
    for c in n(SP.get(w,w)): B.append(c);ow.append(i)
A=[(n(t),u) for t,u in T if n(t)];a=[x[0] for x in A]
N,M=len(a),len(B);import numpy as np
D=np.zeros((N+1,M+1));D[:,0]=range(N+1);D[0]=range(M+1)
for i in range(1,N+1):
    for j in range(1,M+1): D[i,j]=min(D[i-1,j-1]+(0 if a[i-1]==B[j-1] else 1.2),D[i-1,j]+1,D[i,j-1]+1)
tm=[None]*M;i,j=N,M
while i and j:
    if D[i,j]==D[i-1,j-1]+(0 if a[i-1]==B[j-1] else 1.2): tm[j-1]=A[i-1][1];i-=1;j-=1
    elif D[i,j]==D[i-1,j]+1:i-=1
    else:j-=1
idx=[k for k in range(M) if tm[k] is not None]
tm=np.interp(range(M),idx,[tm[k] for k in idx])
out=[]
for i,w in enumerate(W):
    k=[q for q in range(M) if ow[q]==i];out.append([w,round(float(tm[k[0]])-.04,3),round(float(tm[k[-1]])+.08,3)])
json.dump(out,open('words.json','w'),ensure_ascii=False)
print(' '.join(f'{w}@{s:.2f}' for w,s,e in out))
