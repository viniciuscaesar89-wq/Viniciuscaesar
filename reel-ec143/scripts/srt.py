import json
w=json.load(open('words.json'));F=json.load(open('cortes.json'))
def m(t):
    o=0
    for a,b in F:
        if t<a/30: return o/30
        if t<=b/30: return (o+t*30-a)/30
        o+=b-a
    return o/30
f=lambda t:f'00:{int(t//60):02d}:{int(t%60):02d},{int(t*1000)%1000:03d}'
g=[];c=[]
for x in w:
    if c and len(' '.join(y[0] for y in c+[x]))>42: g.append(c);c=[]
    c.append(x)
    if x[0][-1] in '.:' or (x[0][-1]==',' and len(' '.join(y[0] for y in c))>18): g.append(c);c=[]
if c:g.append(c)
st=[m(q[0][1]) for q in g]+[999]
open('legendas.srt','w').write('\n'.join(f'{i+1}\n{f(st[i])} --> {f(min(max(m(q[-1][2]),st[i]+.7),st[i+1]-.02))}\n{" ".join(y[0] for y in q)}\n' for i,q in enumerate(g)))
