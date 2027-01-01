# Cores with the hand-mapped adders swapped in (same rewrites of the rest of the core as repeats)
import re, mapped
for k in ('sk','ks','hc','bk','ripple'):
    for v in range(5):
        s = open(f'rtl_core/{k}_s2_v{v}.v').read()
        i = s.index('endmodule') + len('endmodule\n')
        s = s[:i] + '\n' + mapped.build(k)
        s = s.replace(f'dse_{k}_s2_icg_r16', f'map_{k}_s2_icg_r16'); open(f'rtl_core/map{k}_s2_v{v}.v','w').write(s)
