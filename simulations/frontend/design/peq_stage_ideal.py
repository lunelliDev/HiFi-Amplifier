"""Ideal (op-amp gain 1e8) nodal model of ONE parametric band stage, to choose decision-8 values."""
import numpy as np
from scipy.optimize import brentq
A = 1e8
def stage(f, p, a, tf, tq):
    """f: freq array; p: values; a: gain pot (0 cut end .. 1 boost end, 0.5 centre); tf: freq pot (0 low..1 high); tq: Q pot (0 low Q..1 high Q).
    returns y/x (stage output / input, inverting) and node maxima ratios."""
    names = ["x","sj","y","w","m","q","n1","hp","fa","fb","n2","bp","fc","fd","n3","lp","qb"]
    N = {n:i for i,n in enumerate(names)}; n = len(names)
    out = []; mx = {}
    for fr in f:
        s = 2j*np.pi*fr
        Y = np.zeros((n,n),complex); I = np.zeros(n,complex)
        def R(a_,b_,r):
            g = 1/r
            for (u,v) in ((a_,b_),(b_,a_)):
                if u!="0": Y[N[u],N[u]] += g; 
                if u!="0" and v!="0": Y[N[u],N[v]] -= g
        def C(a_,b_,c): R(a_,b_,1/(s*c))
        def OP(pl, mi, o):   # ideal-ish op-amp: row of output node replaced by V(o) = A (V+ - V-)
            r = N[o]; Y[r,:] = 0; I[r] = 0; Y[r,r] = 1
            if pl!="0": Y[r,N[pl]] -= A
            Y[r,N[mi]] += A
        # source x = 1 V
        r = N["x"]
        # stage summer
        R("x","sj",p["Rin"]); R("y","sj",p["Rf"]); R("bp","sj",p["RB"])
        # gain pot between x and y, wiper w (a=1 at y)
        Pg = p["Pg"]; R("x","w",max(Pg*a,1e-3)); R("y","w",max(Pg*(1-a),1e-3))
        # Q network: w and bp through Rd to m; m -> Q pot top segment -> q (wiper) -> bottom segment -> qb -> Rbq -> gnd; wiper load RLq
        R("w","m",p["Rd"]); R("bp","m",p["Rd"])
        Pq = p["Pq"]; R("m","q",max(Pq*tq,1e-3)); R("q","qb",max(Pq*(1-tq),1e-3)); R("qb","0",p["Rbq"]); R("q","0",p["RLq"])
        # summer A1: + = q, - = n1 ; R5 hp->n1, R4 lp->n1
        R("hp","n1",p["R5"]); R("lp","n1",p["R4"])
        # integrator 1: freq pot divider from hp: top segment hp->fa(wiper), bottom fa->fb->Rbf->gnd ; wiper -> Ri -> n2 ; C1 n2-bp
        Pf = p["Pf"]
        R("hp","fa",max(Pf*(1-tf),1e-3)); R("fa","fb",max(Pf*tf,1e-3)); R("fb","0",p["Rbf"]); R("fa","n2",p["Ri"]); C("n2","bp",p["C1"])
        R("bp","fc",max(Pf*(1-tf),1e-3)); R("fc","fd",max(Pf*tf,1e-3)); R("fd","0",p["Rbf"]); R("fc","n3",p["Ri"]); C("n3","lp",p["C2"])
        OP("0","sj","y"); OP("q","n1","hp"); OP("0","n2","bp"); OP("0","n3","lp")
        # drive x
        Y[r,:] = 0; Y[r,r] = 1; I[r] = 1
        v = np.linalg.solve(Y, I)
        out.append(v[N["y"]])
        for k in ("y","hp","bp","lp","w"): mx[k] = max(mx.get(k,0), abs(v[N[k]]))
    return np.array(out), mx
base = dict(Rin=10e3, Rf=10e3, RB=13.333e3, Pg=10e3, Rd=22e3, Pq=100e3, Rbq=11.1e3, RLq=115e3,
            R5=10e3, R4=10e3, Pf=20e3, Rbf=2.673e3, Ri=5.683e3)
f = np.logspace(np.log10(5), np.log10(80e3), 1500)
db = lambda z: 20*np.log10(np.abs(z))
def curveQ(g):
    pk = np.argmax(np.abs(g)); thr = g[pk]/2; idx = np.where(np.abs(g) >= abs(thr))[0]
    return f[pk]/(f[idx[-1]]-f[idx[0]]), f[pk], g[pk]
# mid band: choose C2 so tf=1 gives f0 = 2190 Hz with r = 1/22.9
def band(C2, r): p = dict(base); p["C2"]=C2; p["C1"]=C2*r; return p
p = band(62e-9, 2.7/62)
for tf in (0, 0.5, 1):
    for tq in (0, 0.5, 1):
        z,mx = stage(f,p,1.0,tf,tq); Q,fp,g = curveQ(db(z))
        zc,_ = stage(f,p,0.0,tf,tq); sym = np.max(np.abs(db(z)+db(zc)))
        print(f"tf={tf} tq={tq}: peak {g:+.2f} dB at {fp:7.1f} Hz, curve Q {Q:.2f}, mirror err {sym:.3f} dB, node max |y| {mx['y']:.2f} hp {mx['hp']:.2f} bp {mx['bp']:.2f} lp {mx['lp']:.2f}")
z,_ = stage(f,p,0.5,0.3,0.7); print("centre detent: max dev", np.max(np.abs(db(z))), "dB")
