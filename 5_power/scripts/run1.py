# rebuild one locked layout (same recipe) and keep its wire data. args: design util
import sys,os,json,time
from librelane.flows import Flow
k,u=sys.argv[1:3]; T=3.6; tag=f'{k}_{u}'; t0=time.time()
C=["nom_ss_100C_1v60","nom_ff_n40C_1v95"]
out=f'/home/user/w/runs/{tag}'; os.makedirs(out,exist_ok=True)
cfg=dict(DESIGN_NAME=k,VERILOG_FILES=[f'/home/user/w/rtl/{k}.v'],CLOCK_PORT='clk',CLOCK_PERIOD=T,FP_CORE_UTIL=int(u),SYNTH_STRATEGY='DELAY 0',
 IO_DELAY_CONSTRAINT=round(80/T,2),RUN_KLAYOUT_XOR=False,PNR_CORNERS=C,RSZ_CORNERS=C)
r=dict(tag=tag)
try:
    m=Flow.factory.get('Classic')(cfg,design_dir=out,pdk='sky130A',pdk_root=os.environ['PDK_ROOT']).start(to='OpenROAD.STAPostPNR').metrics
    r['min_ns']=round(T-float(m['timing__setup__ws']),3)
except BaseException as e: r['err']=str(e)[:400]
r['sec']=round(time.time()-t0)
open('/home/user/w/res.jsonl','a').write(json.dumps(r)+'\n')
