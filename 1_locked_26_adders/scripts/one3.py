# One full LibreLane run. args: tag top file period strategy util
import sys, os, json, time
from librelane.flows import Flow
tag, top, f, T, strat, util = sys.argv[1:7]; stop = sys.argv[7] if len(sys.argv) > 7 else None; T = float(T); t0 = time.time()
out = f'/home/user/w/runs/{tag}'; os.makedirs(out, exist_ok=True)
cfg = dict(DESIGN_NAME=top, VERILOG_FILES=[os.path.abspath(f)], CLOCK_PORT='clk', CLOCK_PERIOD=T, FP_CORE_UTIL=int(util),
           SYNTH_STRATEGY=strat, IO_DELAY_CONSTRAINT=round(80/T, 2), RUN_KLAYOUT_XOR=False, **json.loads(os.environ.get('XTRA','{}')))   # I/O arrive about 0.8 ns after the edge
r = dict(tag=tag, top=top, T=T, strat=strat, util=util, stop=stop)
try:
    m = Flow.factory.get('Classic')(cfg, design_dir=out, pdk='sky130A', pdk_root=os.environ['PDK_ROOT']).start(to=stop).metrics
    g = lambda k: None if m.get(k) is None else float(m[k])
    ws = g('timing__setup__ws')
    r.update(ws=ws, r2r=g('timing__setup_r2r__ws'), hold=g('timing__hold__ws'), min_ns=round(T-ws, 3), area=g('design__instance__area__stdcell'),
             wire=g('route__wirelength'), power=g('power__total'), drc=str(m.get('magic__drc_error__count')), kdrc=str(m.get('klayout__drc_error__count')),
             rdrc=str(m.get('route__drc_errors')), lvs=str(m.get('design__lvs_error__count')), ant=str(m.get('route__antenna_violation__count')))
except BaseException as e: r['err'] = str(e)[:300]
r['sec'] = round(time.time()-t0)
open('/home/user/w/results.jsonl', 'a').write(json.dumps(r)+'\n')
