# input files. random: a, b, cin uniform random. small: signed numbers of random size (typical program values), so many upper bits repeat
import random
random.seed(20261230); N=20010
with open('sim/random.hex','w') as f:
    for _ in range(N): f.write('%x\n'%(random.getrandbits(32)<<33|random.getrandbits(32)<<1|random.getrandbits(1)))
def s(): return random.randrange(-(1<<random.randrange(4,20)),1<<random.randrange(4,20))&0xffffffff
with open('sim/small.hex','w') as f:
    for _ in range(N): f.write('%x\n'%(s()<<33|s()<<1|0))
