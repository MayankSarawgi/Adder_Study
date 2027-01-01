# one LibreLane run with the locked recipe (see 1_locked_26_adders/RULES.md); called by run_layout.sh
import sys, os, glob, shutil
from librelane.flows import Flow
f, util, T, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
top = os.path.basename(f)[:-2]; C = ["nom_ss_100C_1v60", "nom_ff_n40C_1v95"]
cfg = dict(DESIGN_NAME=top, VERILOG_FILES=[f], CLOCK_PORT='clk', CLOCK_PERIOD=T, FP_CORE_UTIL=util, SYNTH_STRATEGY='DELAY 0',
           IO_DELAY_CONSTRAINT=round(80/T, 2), RUN_KLAYOUT_XOR=False, PNR_CORNERS=C, RSZ_CORNERS=C,
           SETUP_VIOLATION_CORNERS=[''])   # 3.6 ns is deliberately too tight, so missing it must not stop the run
m = Flow.factory.get('Classic')(cfg, design_dir=out, pdk='sky130A', pdk_root=os.environ['PDK_ROOT']).start().metrics
fin = sorted(glob.glob(f'{out}/runs/*/final'), key=os.path.getmtime)[-1]
shutil.copy(f'{fin}/nl/{top}.nl.v', out); shutil.copy(f'{fin}/gds/{top}.gds', out)
g = lambda k: m.get(k)
open(f'{out}/result.txt', 'w').write(
    f"delay {T-float(g('timing__setup__ws')):.3f} ns (slowest corner, after routing) | worst hold slack {float(g('timing__hold__ws')):.3f} ns\n"
    f"DRC errors: magic {g('magic__drc_error__count')}, klayout {g('klayout__drc_error__count')}, routing {g('route__drc_errors')} | LVS errors: {g('design__lvs_error__count')}\n")
