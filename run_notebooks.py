"""Execute the new reference notebooks using IPython and persist real rich outputs."""
from pathlib import Path
import json,sys,time,os,hashlib
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
P=Path(__file__).resolve().parent
os.chdir(P)
if os.environ.get('EXTRA_DEPS'):
 sys.path.append(os.environ['EXTRA_DEPS'])
# Preserve the installed numpy/pandas first; optional app dependencies go last.
import numpy, pandas, matplotlib
matplotlib.use('Agg')
manifest=P/'results'/'notebook_execution_manifest.json'
only=sys.argv[1:]
results=json.loads(manifest.read_text()) if only and manifest.exists() else []
for p in sorted(P.glob('[0-9][0-9]_*.ipynb')):
 if only and not any(p.name.startswith(x) for x in only):continue
 results=[x for x in results if x['notebook']!=p.name]
 start=time.monotonic()
 nb=json.loads(p.read_text()); count=0
 InteractiveShell.clear_instance()
 shell=InteractiveShell.instance()
 for idx,c in enumerate(nb['cells']):
  if c['cell_type']!='code':continue
  count+=1;c['execution_count']=count
  with capture_output() as cap:
   r=shell.run_cell(''.join(c['source']),store_history=False)
  outputs=[]
  if cap.stdout: outputs.append({'output_type':'stream','name':'stdout','text':cap.stdout})
  if cap.stderr: outputs.append({'output_type':'stream','name':'stderr','text':cap.stderr})
  for rich in cap.outputs:
   outputs.append({'output_type':'display_data','data':rich.data,'metadata':rich.metadata})
  c['outputs']=outputs
  if not r.success:
   print('FAILED',p.name,idx,cap.stdout[-2000:],cap.stderr[-2000:],flush=True)
   sys.exit(1)
  print(p.name,'cell',count,'OK',flush=True)
 nb['metadata']['provenance']['executed']=True
 p.write_text(json.dumps(nb,ensure_ascii=False,indent=1))
 results.append({'notebook':p.name,'executed_code_cells':count,'errors':0,'seconds':round(time.monotonic()-start,2),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 results.sort(key=lambda x:x['notebook'])
 manifest.write_text(json.dumps(results,indent=2))
 print('PASS',p.name,count,'cells',flush=True)
print('TOTAL',len(results),'notebooks',sum(x['executed_code_cells'] for x in results),'cells',flush=True)
