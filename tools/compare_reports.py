import json,sys
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
def side(f): return (f['name'],f['start'],f['end'],*[f[k][j] for k in('startLoc','endLoc') for j in('line','column','position')])
def rows(r): return [(d['format'],d['lines'],d['tokens'],side(d['firstFile']),side(d['secondFile']),d['fragment']) for d in r['duplicates']]
x,y=rows(a),rows(b); X,Y=set(x),set(y)
print('jscpd',len(x),'bcpd',len(y),'same',len(X&Y),'only jscpd',len(X-Y),'only bcpd',len(Y-X),'same order',x==y)
for n,s in(('jscpd',X-Y),('bcpd',Y-X)):
    for r in sorted(s)[:4]: print(n,r[:5])
for k in ['total']: 
    p,q=a['statistics'][k],b['statistics'][k]
    print({i:(p[i],q[i]) for i in q if p[i]!=q[i]} or 'totals equal')
for f,p in a['statistics']['formats'].items():
    q=b['statistics']['formats'].get(f,{}); d={i:(p[i],q.get(i)) for i in q if p[i]!=q[i]}
    if d or not q: print(f,d or 'missing')
