"""specs/*.json -> characters/*.glb (PLACEHOLDER quality). Standard library only."""
import json, math, struct, glob, os
from math import sin, cos, pi
B = [("root",None,(0,0,0)),("hips","root",(0,.92,0)),("chest","hips",(0,1.17,0)),("head","chest",(0,1.43,0))]
for s,x in (("L",1),("R",-1)):
    B += [("arm"+s,"chest",(x*.15,1.34,0)),("fore"+s,"arm"+s,(x*.27,1.11,0)),
          ("leg"+s,"hips",(x*.08,.9,0)),("shin"+s,"leg"+s,(x*.08,.49,0))]
sub=lambda a,b:tuple(i-j for i,j in zip(a,b))
lerp=lambda a,b,t:tuple(i+(j-i)*t for i,j in zip(a,b))
rgb=lambda h:[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]

def build(S):
    bones=list(B); J=lambda n:[b[0] for b in bones].index(n); P=lambda n:bones[J(n)][2]
    parts={}
    def add(part,col,V,F,W,morph=None):
        parts.setdefault(part,[]).append((col,V,F,W,morph or {}))
    def loft(part,col,rings,joints,n=14):
        V=[];F=[];W=[]
        for k,(c,rx,rz) in enumerate(rings):
            for i in range(n):
                a=2*pi*i/n; V.append((c[0]+rx*cos(a),c[1],c[2]+rz*sin(a))); W.append(joints[k])
        for k in range(len(rings)-1):
            for i in range(n):
                a=k*n+i;b=k*n+(i+1)%n;c=a+n;d=b+n; F+= [(a,b,c),(b,d,c)]
        add(part,col,V,F,W)
    def limb(part,col,a,b,r0,r1,j0,j1):
        loft(part,col,[(lerp(a,b,t),r0+(r1-r0)*t,r0+(r1-r0)*t) for t in (0,.5,.85,1)],
             [J(j0)]*3+[J(j1)],10)
    f=S["face"]; hy=1.57; hw=f["width"]; hh=f["length"]; hd=.115
    def width(t):  # t: -1 chin, +1 crown
        w=math.sqrt(max(0,1-t*t))
        if t<0: w*=1-(1-f["jaw"])*(-t)**1.5
        return hw*(w+(1-f["jaw"])*0.05*(t<-.9))
    def front(x,y):
        t=max(-.99,min(.99,(y-hy)/hh)); w=max(width(t),1e-4)
        return hd*math.sqrt(max(0,1-t*t))**.6*math.sqrt(max(0,1-(x/w)**2))
    N,M=24,18; V=[];F=[]
    for k in range(M+1):
        t=-cos(pi*k/M); y=hy+hh*t
        if k<M//3: y-=f["chin"]*(-t)**4
        for i in range(N):
            a=2*pi*i/N
            V.append((width(t)*cos(a),y,hd*math.sqrt(max(0,1-t*t))**.6*sin(a)))
    for k in range(M):
        for i in range(N):
            a=k*N+i;b=k*N+(i+1)%N; F+=[(a,a+N,b),(b,a+N,b+N)]
    add("head",S["skin"],V,F,[J("head")]*len(V))
    def decal(col,pts,lift,morph):
        c=(sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts))
        fine=[]
        for i,p in enumerate(pts):
            q=pts[(i+1)%len(pts)]; fine+=[p,((p[0]+q[0])/2,(p[1]+q[1])/2)]
        fine.append(c)
        at=lambda p:(p[0],p[1],front(*p)+lift*2); V=[at(p) for p in fine]; n=len(fine)-1
        F=[(n,i,(i+1)%n) for i in range(n)]
        md={k:[sub(at(fn(p)),v) for p,v in zip(fine,V)] for k,fn in morph.items()}
        add("face",col,V,F,[J("head")]*len(V),md)
    E=f["eye"]; ex,ey,ew,eh,tilt=E["gap"],1.555,E["w"],E["h"],E["tilt"]
    names=("blink","smile","angry","mouth_open")
    mo=lambda **k:{n:k.get(n,lambda p:p) for n in names}
    for s in (1,-1):
        def oval(sw,sh,dy=0,flat=E["lid"]):
            out=[]
            for i in range(12):
                a=2*pi*i/12; u=cos(a)*sw; v=sin(a)*sh
                if v>0: v*=flat
                out.append((s*(ex+u),ey+dy+v+u*tilt))
            return out
        base=lambda p:ey-eh*.6+(s*p[0]-ex)*tilt
        shut=lambda p:(p[0],base(p)+(p[1]-base(p))*.06)
        em=mo(blink=shut,smile=lambda p:(p[0],p[1]+max(0,base(p)+eh*.6-p[1])*.5))
        decal("ffffff",oval(ew,eh),.002,em)
        decal(S["eye_color"],oval(ew*.6,eh*.85),.003,em)
        decal("15101a",oval(ew*.27,eh*.45),.004,em)
        decal("ffffff",oval(ew*.14,eh*.16,eh*.35),.005,em)
        lid=[(s*(ex+ew*u),ey+eh*E["lid"]*v+ew*u*tilt) for u,v in ((-1.1,.2),(-.5,.95),(.3,1.05),(1.2,.4),(.4,1.35),(-.5,1.25))]
        decal("1a1218",lid,.006,mo(blink=shut))
        br=[(s*(ex-ew),ey+eh+.015),(s*(ex+ew),ey+eh+.018+tilt*ew),(s*(ex+ew),ey+eh+.022+tilt*ew),(s*(ex-ew),ey+eh+.021)]
        decal(S["hair"]["color"],br,.004,mo(angry=lambda p:(p[0],p[1]-.02 if abs(p[0])<ex else p[1]+.004)))
    my=hy-hh*.55
    decal("8c3b46",[(-.022,my),(0,my-.002),(.022,my),(0,my+.002)],.003,
          mo(smile=lambda p:(p[0]*1.3,p[1]+(.008 if p[0] else -.004)),
             mouth_open=lambda p:(p[0]*.8,my+(p[1]-my)*7),angry=lambda p:(p[0],p[1]-(.006 if p[0] else 0))))
    # hair: cap plus spring-bone locks
    H=S["hair"]
    cap=[]
    for t,g in ((.45,1.1),(.7,1.12),(.9,1.15),(1.0,1)):
        cap.append(((0,hy+hh*t+(.012 if t>.8 else 0),-.004),width(min(t,.97))*g+.004,hd*math.sqrt(max(0,1-t*t))**.6*g+.01))
    loft("hair",H["color"],cap,[J("head")]*4,20)
    for li,L in enumerate(H["locks"]):
        x,y,z=L["root"]; dx,dy,dz=L["dir"]; parent="head"; pts=[]; js=[]
        for k in range(4):
            u=k/3; pts.append((x+dx*u+x*L.get("curl",0)*sin(pi*u),y+dy*u,z+dz*u))
        for k in range(3):
            n=f"hair{li}_{k}"; bones.append((n,parent,pts[k])); parent=n; js.append(J(n))
        loft("hair",H["color"],[(p,L["w"]*(1-.3*k),L["w"]*.4*(1-.27*k)) for k,p in enumerate(pts)],js+[js[-1]],8)
    # body and outfit
    O=S["outfit"]; bw=S["build"]
    sk=S["skin"]
    loft("body",sk,[((0,1.38,0),.035,.035),((0,1.49,-.01),.032,.032)],[J("chest"),J("head")],10)
    loft("outfit",O["top"],[((0,.93,0),.12*bw,.08),((0,1.05,0),.095*bw,.07),((0,1.25,0),.13*bw,.09),((0,1.36,0),.14*bw,.065),((0,1.41,0),.04,.04)],
         [J("hips"),J("hips"),J("chest"),J("chest"),J("chest")])
    for s in "LR":
        x=1 if s=="L" else -1
        limb("outfit",O["top"],P("arm"+s),P("fore"+s),.042*bw,.033,"arm"+s,"fore"+s)
        hand=(x*.38,.89,0)
        limb("outfit" if O["sleeves"] else "body",O["top"] if O["sleeves"] else sk,P("fore"+s),hand,.033,.022,"fore"+s,"fore"+s)
        limb("body",sk,hand,(x*.41,.82,0),.026,.01,"fore"+s,"fore"+s)
        limb("body",O["legs"],P("leg"+s),P("shin"+s),.065*bw,.045,"leg"+s,"shin"+s)
        limb("body",O["legs"],P("shin"+s),(x*.08,.08,0),.045,.03,"shin"+s,"shin"+s)
        limb("outfit",O["trim"],(x*.08,.13,0),(x*.08,0,.03),.04,.055,"shin"+s,"shin"+s)
    hem,flare=O["hem"],O["flare"]
    loft("outfit",O["bottom"],[((0,.98,0),.115*bw,.085),((0,(.98+hem)/2,0),.14*bw+flare/2,.11+flare/2),((0,hem,0),.15*bw+flare,.11+flare)],[J("hips")]*3,18)
    loft("accessory",O["trim"],[((0,.96,0),.125*bw,.095),((0,1.0,0),.12*bw,.09)],[J("hips")]*2,18)
    return bones,parts

def write(path,bones,parts):
    blob=bytearray(); views=[]; acc=[]; mats=[]; meshes=[]
    def A(data,fmt,ctype,typ,mm=False):
        while len(blob)%4: blob.append(0)
        o=len(blob)
        for r in data: blob.extend(struct.pack("<"+fmt,*r))
        views.append({"buffer":0,"byteOffset":o,"byteLength":len(blob)-o})
        a={"bufferView":len(views)-1,"componentType":ctype,"count":len(data),"type":typ}
        if mm: a["min"]=[min(c) for c in zip(*data)]; a["max"]=[max(c) for c in zip(*data)]
        acc.append(a); return len(acc)-1
    names=[b[0] for b in bones]
    nodes=[{"name":n,"translation":list(sub(p,bones[names.index(par)][2]) if par else p)} for n,par,p in bones]
    for i,(n,par,p) in enumerate(bones):
        if par: nodes[names.index(par)].setdefault("children",[]).append(i)
    ibm=A([(1,0,0,0,0,1,0,0,0,0,1,0,-p[0],-p[1],-p[2],1) for _,_,p in bones],"16f",5126,"MAT4")
    roots=[0]
    for part,prims in parts.items():
        targets=sorted({k for p in prims for k in p[4]}); out=[]
        for col,V,F,W,md in prims:
            nm=[[0,0,0] for _ in V]
            for a,b,c in F:
                u=sub(V[b],V[a]); v=sub(V[c],V[a])
                n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
                for i in (a,b,c):
                    for k in range(3): nm[i][k]+=n[k]
            nm=[[c/(math.hypot(*n) or 1) for c in n] if any(n) else [0,1,0] for n in nm]
            mats.append({"name":f"{part}_{col}","doubleSided":True,"pbrMetallicRoughness":{"baseColorFactor":rgb(col),"metallicFactor":0,"roughnessFactor":1}})
            pr={"material":len(mats)-1,"indices":A([(i,) for f in F for i in f],"H",5123,"SCALAR"),
                "attributes":{"POSITION":A(V,"3f",5126,"VEC3",True),"NORMAL":A(nm,"3f",5126,"VEC3"),
                 "JOINTS_0":A([(j,0,0,0) for j in W],"4H",5123,"VEC4"),"WEIGHTS_0":A([(1,0,0,0)]*len(V),"4f",5126,"VEC4")}}
            if targets: pr["targets"]=[{"POSITION":A(md.get(t,[(0,0,0)]*len(V)),"3f",5126,"VEC3",True)} for t in targets]
            out.append(pr)
        m={"name":part,"primitives":out}
        if targets: m["extras"]={"targetNames":targets}
        meshes.append(m); roots.append(len(nodes)); nodes.append({"name":part,"mesh":len(meshes)-1,"skin":0})
    times=A([(0,),(1.5,),(3,)],"f",5126,"SCALAR",True); ch=[]; sm=[]
    for bone,axis,amp in (("chest",0,.025),("head",2,.04),("armL",2,.05),("armR",2,-.05)):
        q=[0,0,0,1]; q2=[0,0,0,cos(amp/2)]; q2[axis]=sin(amp/2)
        sm.append({"input":times,"output":A([q,q2,q],"4f",5126,"VEC4")})
        ch.append({"sampler":len(sm)-1,"target":{"node":names.index(bone),"path":"rotation"}})
    g={"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":roots}],"nodes":nodes,"meshes":meshes,"materials":mats,
       "skins":[{"joints":list(range(len(bones))),"inverseBindMatrices":ibm}],"animations":[{"name":"idle","samplers":sm,"channels":ch}],
       "accessors":acc,"bufferViews":views,"buffers":[{"byteLength":len(blob)}]}
    j=json.dumps(g,separators=(",",":")).encode(); j+=b" "*(-len(j)%4); blob+=b"\0"*(-len(blob)%4)
    with open(path,"wb") as f:
        f.write(struct.pack("<4sII",b"glTF",2,28+len(j)+len(blob))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(blob),b"BIN\0")+blob)

if __name__=="__main__":
    os.makedirs("characters",exist_ok=True); index=[]
    for p in sorted(glob.glob("specs/*.json")):
        S=json.load(open(p)); n=os.path.basename(p)[:-5]; bones,parts=build(S)
        write(f"characters/{n}.glb",bones,parts); index.append(n)
        print(n,"triangles:",sum(len(x[2]) for v in parts.values() for x in v),"KB:",os.path.getsize(f"characters/{n}.glb")//1024)
    json.dump(index,open("characters/index.json","w"))
