# stress runner: tag top file util T [json overrides]
import sys,os,json,time
from librelane.flows import Flow
tag,top,f,util,T=sys.argv[1:6]; T=float(T); ov=json.loads(sys.argv[6]) if len(sys.argv)>6 else {}; t0=time.time()
C=["nom_ss_100C_1v60","nom_ff_n40C_1v95"]
out=f'/home/user/w/runs/{tag}'; os.makedirs(out,exist_ok=True)
cfg=dict(DESIGN_NAME=top,VERILOG_FILES=[os.path.abspath(f)],CLOCK_PORT='clk',CLOCK_PERIOD=T,FP_CORE_UTIL=float(util),SYNTH_STRATEGY='DELAY 0',
 IO_DELAY_CONSTRAINT=round(80/T,2),RUN_KLAYOUT_XOR=False,PNR_CORNERS=C,RSZ_CORNERS=C)
full=ov.pop('FULL',0); cfg.update(ov)
r=dict(tag=tag,top=top,util=float(util),T=T,ov=ov)
try:
    m=Flow.factory.get('Classic')(cfg,design_dir=out,pdk='sky130A',pdk_root=os.environ['PDK_ROOT']).start(to=None if full else 'OpenROAD.STAPostPNR').metrics
    r['min_ns']=round(T-float(m['timing__setup__ws']),3); r['hold']=float(m['timing__hold__ws']); r['wire']=float(m['route__wirelength']); r['rdrc']=str(m.get('route__drc_errors'))
    r['lvs']=str(m.get('design__lvs_error__count')); r['drc']=str(m.get('magic__drc_error__count'))
except BaseException as e: r['err']=str(e)[:400]
r['sec']=round(time.time()-t0)
open('/home/user/w/res.jsonl','a').write(json.dumps(r)+'\n')
