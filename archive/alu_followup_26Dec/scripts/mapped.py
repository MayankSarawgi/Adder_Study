# A2: the same five adders, but built directly from sky130 gates so synthesis cannot rebuild them.
# Each merge gate inverts, so signals alternate between true and inverted; an inverter is added where two signals disagree.
import re
ns = {}
src = open('mkrtl.py').read(); W = re.search(r"W = '''(.*?)'''", src, re.S)[1]
def levels(kind, n=32):
    """List of levels; each level maps bit i -> the lower bit it merges with."""
    L = []
    if kind == 'ks':
        for d in (1,2,4,8,16): L.append({i: i-d for i in range(d, n)})
    if kind == 'sk':
        for d in (1,2,4,8,16): L.append({i: (i//d)*d-1 for i in range(n) if i & d})
    if kind == 'bk':
        for d in (1,2,4,8,16): L.append({i: i-d for i in range(n) if i % (2*d) == 2*d-1})
        for d in (8,4,2,1): L.append({i: i-d for i in range(n) if i % (2*d) == d-1 and i >= 2*d})
    if kind == 'hc':
        L.append({i: i-1 for i in range(1, n, 2)})
        for d in (2,4,8,16): L.append({i: i-d for i in range(d+1 if d%2==0 else d, n) if i % 2 == 1 and i >= d})
        L.append({i: i-1 for i in range(2, n, 2)})
    if kind == 'ripple': L = [{i: i-1} for i in range(1, n)]
    return L
def build(kind, n=32):
    o, k = [], [0]
    C = lambda cell, **p: o.append(f"    sky130_fd_sc_hd__{cell} u{len(o)} (" + ', '.join(f'.{a}({b})' for a, b in p.items()) + ');')
    def new(): k[0] += 1; o.append(f'    wire n{k[0]};'); return f'n{k[0]}'
    def gate(cell, out, **p): w = new(); C(cell, **p, **{out: w}); return w
    inv = {}
    def pol(sig, want):                      # sig = (name, inverted?)
        if sig[1] == want: return sig[0]
        if sig[0] not in inv: inv[sig[0]] = gate('inv_2', 'Y', A=sig[0])
        return inv[sig[0]]
    P0 = [gate('xor2_1', 'X', A=f'a[{i}]', B=f'b[{i}]') for i in range(n)]
    G = [(gate('nand2_1', 'Y', A=f'a[{i}]', B=f'b[{i}]'), 1) for i in range(n)]            # inverted generate
    G[0] = (gate('maj3_1', 'X', A='a[0]', B='b[0]', C='cin'), 0)
    P = [(gate('nor2_1', 'Y', A=f'a[{i}]', B=f'b[{i}]'), 1) for i in range(n)]             # inverted propagate (a OR b)
    span = list(range(n))                    # lowest bit each group covers
    for lev in levels(kind, n):
        ng, np_, ns_ = {}, {}, {}
        for i, j in lev.items():
            assert span[i] == j + 1, (kind, i, j, span[i])
            want = G[i][1]                    # follow the upper group's polarity
            gh, gl, ph = G[i][0], pol(G[j], want), pol(P[i], want)
            ng[i] = (gate('a21oi_1', 'Y', A1=ph, A2=gl, B1=gh), 1) if want == 0 else (gate('o21ai_1', 'Y', A1=ph, A2=gl, B1=gh), 0)
            ns_[i] = span[j]
            if span[j] > 0:                   # propagate is only needed while the group does not reach bit 0
                pl = pol(P[j], want)
                np_[i] = (gate('nand2_1', 'Y', A=ph, B=pl), 1) if want == 0 else (gate('nor2_1', 'Y', A=ph, B=pl), 0)
        for i in ng: G[i] = ng[i]; span[i] = ns_[i]
        for i in np_: P[i] = np_[i]
    assert not any(span), kind
    C('xor2_1', A=P0[0], B='cin', X='sum[0]')
    for i in range(1, n):
        c, neg = G[i-1]
        C('xnor2_1' if neg else 'xor2_1', A=P0[i], B=c, **{'Y' if neg else 'X': f'sum[{i}]'})
    C('buf_2', A=pol(G[n-1], 0), X='cout')
    return f'''module add{n} (input wire [{n-1}:0] a, input wire [{n-1}:0] b, input wire cin, output wire [{n-1}:0] sum, output wire cout);
''' + '\n'.join(o) + '\nendmodule\n'
if __name__ == '__main__':
    for k in ('ripple','bk','hc','sk','ks'):
        m = build(k); open(f'rtl_add/addm_{k}.v','w').write(W.format(top=f'addm_{k}', inst='add32 u (.a(ra), .b(rb), .cin(rc), .sum(s), .cout(c));') + m)
        print(k, m.count('sky130_fd'), 'gates')
