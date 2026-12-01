"""Автоматический запуск новых экспериментов с журналом и параметрами среды."""
from pathlib import Path
import subprocess
import sys
import os
import json
from datetime import datetime,timezone
from time import perf_counter
from importlib.metadata import version

ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=[('08_research/01_maxcut/experiment.py',['--steps','61','--shots','1024','--seed','42','--out',str(ROOT/'08_research/01_maxcut/results')]),
         ('08_research/02_routes/experiment.py',[])]
SCRIPTS += [(str(p.relative_to(ROOT)),[]) for section in ('09_models','10_quantum_research','11_signal_research') for p in sorted((ROOT/section).glob('*.py'))]
SCRIPTS += [('12_experiment_tools/01_parallel.py',[])]


def main():
    out=ROOT/'results'/'research_run';out.mkdir(parents=True,exist_ok=True)
    manifest={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'platform':sys.platform,'versions':{m:version(m) for m in ('numpy','matplotlib')},'runs':[]}
    env=dict(os.environ,MPLBACKEND='Agg',PYTHONIOENCODING='utf-8')
    for i,(path,args) in enumerate(SCRIPTS,1):
        t=perf_counter();cmd=[sys.executable,str(ROOT/path),*args]
        run=subprocess.run(cmd,cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
        (out/f'{i:02d}.log').write_text(run.stdout+'\n'+run.stderr,encoding='utf-8')
        manifest['runs'].append(dict(script=path,args=args,returncode=run.returncode,seconds=perf_counter()-t))
        print(path,'OK' if run.returncode==0 else 'ОШИБКА')
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    return int(any(r['returncode'] for r in manifest['runs']))


if __name__=='__main__':
    sys.exit(main())
