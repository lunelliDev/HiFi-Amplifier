import numpy as np
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'peq_stage_ideal.py')).read().split("base = dict")[0])
db = lambda z: 20*np.log10(np.abs(z))
V = dict(Rin=10e3, Rf=10e3, RB=13.3e3, Pg=10e3, Rd=8.25e3, Pq=100e3, Rbq=15.8e3, RLq=26.7e3,
         R5=10e3, R4=10e3, Pf=20e3, Rbf=2.43e3, Ri=5.62e3)
bands = [("Bass",20,200,620e-9,27e-9),("Lows",60,600,200e-9,9.1e-9),("Mid",200,2000,62e-9,2.7e-9),
         ("High",600,6000,20e-9,910e-12),("Higher",2000,20000,6.2e-9,270e-12)]
def pk(p,a,tf,tq,f):
    z,mx = stage(f,p,a,tf,tq); g=db(z); k=np.argmax(np.abs(g))
    idx=np.where(np.abs(g)>=abs(g[k])/2)[0]; return f[k], g[k], f[k]/(f[idx[-1]]-f[idx[0]]), mx, g
for name,lo,hi,C2,C1 in bands:
    p = dict(V,C2=C2,C1=C1); f = np.logspace(np.log10(lo/8), np.log10(min(hi*8,2e5)), 700)
    fl,_,_,_,_ = pk(p,1,0,0.5,f); fh,_,_,_,_ = pk(p,1,1,0.5,f)
    _,g12,qlo,mx,gb = pk(p,1,0.5,0,f); _,_,qhi,_,_ = pk(p,1,0.5,1,f)
    _,_,_,_,gc = pk(p,0,0.5,0,f); mir = np.max(np.abs(gb+gc))
    print(f"{name:6s} {lo}-{hi} Hz: f {fl:.0f}–{fh:.0f} Hz, peak {g12:+.2f} dB, curve Q {qlo:.2f}–{qhi:.2f}, mirror {mir:.3f} dB, nodes hp {mx['hp']:.2f} lp {mx['lp']:.2f} bp {mx['bp']:.2f} y {mx['y']:.2f}")
p = dict(V,C2=62e-9,C1=2.7e-9); f0=np.array([pk(p,1,0.5,0.5,np.logspace(2,3.6,400))[0]])
print("gain law at f0 (a = 0.5 0.6 0.7 0.75 0.8 0.9 1):", " ".join(f"{db(stage(f0,p,a,0.5,0.5)[0])[0]:+.2f}" for a in (0.5,0.6,0.7,0.75,0.8,0.9,1.0)))
