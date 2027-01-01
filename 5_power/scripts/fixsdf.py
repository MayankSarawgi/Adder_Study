# exclusive-OR gates get two delays per input (output follows / output opposes); the simulator keeps only one, so use avg | first | last
import re,sys
src,dst,mode=sys.argv[1:4]; out=[];prev=None
R=re.compile(r'^(\s*\((?:IOPATH|INTERCONNECT) (?:\([^)]*\)|\S+) \S+) (.*)\)\s*$')
def nums(s): 
    r=[]
    for g in re.findall(r'\(([^()]*)\)',s):
        y=[float(q) for q in g.split(':') if q]; r.append(sum(y)/len(y))
    return r
fmt=lambda k,c:k+' '+' '.join('(%.4f:%.4f:%.4f)'%(y,y,y) for y in c)+')\n'
for l in open(src):
    l=l.replace('u\\.u','u_u'); m=R.match(l)
    if m and 'INTERCONNECT' in m[1] and '.' not in m[1].split()[1]: continue   # chip pins: zero wire delay
    if m and 'INTERCONNECT' in m[1] and '.' not in m[1].split()[2]: continue
    if m:
        c=nums(m[2])
        if prev and prev[0]==m[1]:
            a=prev[1]; c=a if mode=='first' else c if mode=='last' else [(p+q)/2 for p,q in zip(a,c)]; out.pop()
        out.append(fmt(m[1],c)); prev=(m[1],c)
    else: prev=None; out.append(l)
open(dst,'w').writelines(out)
