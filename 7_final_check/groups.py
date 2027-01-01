# which carry groups (i:j) does a design contain (as generate functions, either polarity), vs textbook
import sys,re
sys.path.insert(0,'/home/user/adder_study/verify');import check as C
src=open(C.__file__).read()
def nets(f):
    # rerun go() but keep b and val
    ns=dict(C.__dict__);s=src[src.index('def go(f):'):src.index("if __name__")].replace('return f,bad,sorted(lat),mos','return b,val')
    exec(s,ns);return ns['go'](f)
def groups(f):
    b,val=nets(f);V=lambda i:b.mk(i,0,1);have={x[0] for x in val.values()};out=set()
    for j in range(32):
        g=0
        for i in range(j,32):
            x,y=V(1+2*i),V(2+2*i);g=b.ite(x,b.ite(y,1,g),b.ite(y,g,0))
            if i>j and (g in have or b.ite(g,0,1) in have): out.add((i,j))
    c=V(0)
    for i in range(32):
        x,y=V(1+2*i),V(2+2*i);c=b.ite(x,b.ite(y,1,c),b.ite(y,c,0))
        if c in have or b.ite(c,0,1) in have: out.add((i,-1))
    return out
R='/home/user/adder_study/'
for k in('sk','ks','hc','bk'):
    t=groups(R+f'1_locked_26_adders/verilog/{k}_sized.v')
    for n in([k+'_fair'] if k!='sk' else ['sk_fair','sk_fair2','sk_fair3','sk_fair4','sk_fair5','sk_fair6']):
        g=groups(R+f'2_equal_effort_and_stress_test/verilog/{n}.v')
        print(n,'textbook groups',len(t),'kept',len(t&g),'new',len(g-t))
