import random
random.seed(99); N=20010; M=0xffffffff
s=lambda:random.randrange(-(1<<random.randrange(4,20)),1<<random.randrange(4,20))&M
def w(n,g):
    with open(f'sim/{n}.hex','w') as f:
        for _ in range(N): a,b,c=g(); f.write('%x\n'%((a&M)<<33|(b&M)<<1|c))
w('sub',lambda:(s(),~s()&M,1))                       # a-b on typical program values
base=[random.getrandbits(32)&~3 for _ in range(4)]
w('addr',lambda:(random.choice(base),random.randrange(0,2048,4),0))  # memory address = one of 4 base registers + offset
st=[0x80000000]
def pc(): st[0]=(st[0]+4)&M if random.random()<.85 else (st[0]+random.randrange(-512,512,4))&M; return st[0],4,0
w('pc',pc)                                           # program counter + 4 with some jumps
