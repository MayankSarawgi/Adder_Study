# independent runner: one LibreLane run. args: tag top file util [full]
import sys,os,json,time
from librelane.flows import Flow
tag,top,f,util=sys.argv[1:5]; full=len(sys.argv)>5; T=3.6; t0=time.time()
C=["nom_ss_100C_1v60","nom_ff_n40C_1v95"]
out=f'/home/user/w/runs/{tag}'; os.makedirs(out,exist_ok=True)
cfg=dict(DESIGN_NAME=top,VERILOG_FILES=[os.path.abspath(f)],CLOCK_PORT='clk',CLOCK_PERIOD=T,FP_CORE_UTIL=float(util),SYNTH_STRATEGY='DELAY 0',
 IO_DELAY_CONSTRAINT=round(80/T,2),RUN_KLAYOUT_XOR=False,PNR_CORNERS=C,RSZ_CORNERS=C)
r=dict(tag=tag,top=top,util=float(util),full=full)
try:
    m=Flow.factory.get('Classic')(cfg,design_dir=out,pdk='sky130A',pdk_root=os.environ['PDK_ROOT']).start(to=None if full else 'OpenROAD.STAPostPNR').metrics
    r['metrics']={k:(v if isinstance(v,(int,str)) else float(v)) for k,v in m.items() if v is not None and ('timing' in k or 'drc' in k or 'lvs' in k or 'antenna' in k or 'area' in k or 'wirelength' in k)}
except BaseException as e: r['err']=str(e)[:400]
r['sec']=round(time.time()-t0)
open('/home/user/w/res.jsonl','a').write(json.dumps(r)+'\n')
