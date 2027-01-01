import json,re,glob,subprocess,sys
area={json.loads(l)['tag']:json.loads(l).get('area') for l in open('results.jsonl') if '"v_' in l}
ch=dict(x.split() for x in subprocess.run([sys.executable,'chain.py'],capture_output=True,text=True).stdout.splitlines())
rows=[]
for l in open('re_v.txt'):
    p=l.split()
    if 'RE_WS' not in p: print('BAD',l); continue
    rows.append((round(float(p[-1])-float(p[3])*1e9,2),p[0],p[-1],round(area.get(p[0]) or 0),ch.get(p[0])))
for r in sorted(rows): print(*r)
