"""Races bcpd, jscpd and jscpd-rs in turns: race.py NAME FOLDER ROUNDS BCPD JSCPD JSCPD_RS (paths of the native binaries)."""
import subprocess,time,os,sys,statistics as st
name,d,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
F=['-f','typescript,javascript,tsx,jsx','--max-size','10mb','--silent']
bc,js,rs=sys.argv[4:7]
T={'bcpd':[bc,d,'--max-size','10','-s'],
 'jscpd native':[js,d]+F, 'jscpd-rs native':[rs,d,'--max-lines','1000000']+F,

 'jscpd-rs defaults':[rs,d,'-f','typescript,javascript,tsx,jsx','--silent']}
R={k:[] for k in T}; M={k:0 for k in T}
for i in range(n+1):
    ks=list(T); ks=ks[i%len(ks):]+ks[:i%len(ks)]
    for k in ks:
        t=time.perf_counter(); p=subprocess.Popen(T[k],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        _,s,u=os.wait4(p.pid,0); e=time.perf_counter()-t; p.returncode=s
        if i: R[k].append(e); M[k]=max(M[k],u.ru_maxrss)
        if s: print(k,'exit',s)
for k in T: print(f'{name:8}{k:17} median {st.median(R[k]):.3f} min {min(R[k]):.3f} max {max(R[k]):.3f}  mem {M[k]//1024} MB  n={len(R[k])}')
