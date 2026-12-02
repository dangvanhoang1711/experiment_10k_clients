"""Submit remaining FedAvg seeds, at most two jobs/account and 11.5h/session."""
import ast
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import nbformat
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/cloud_dispatch'))
import dispatcher as d

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--owner')
    parser.add_argument('--session-hours',type=float,default=11.5)
    args=parser.parse_args()
    assert 0 < args.session_hours <= 11.5
    path=ROOT/'runs/10k-capacity-wave.json'
    ledger=json.loads(path.read_text()) if path.exists() else []
    def save():
        temp=path.with_suffix('.tmp');temp.write_text(json.dumps(ledger,indent=2));temp.replace(path)
    previous=[]
    for name in ('10k-first-wave.json', '10k-next-wave.json', '10k-canperfl-wave.json'):
        p=ROOT/'runs'/name
        if p.exists():previous+=json.loads(p.read_text())
    known={r['slug'] for r in previous+ledger}
    tokens=sorted((Path.home()/'.kaggle/accounts').glob('*.mcp-token'))
    # Previously observed zero-GPU account remains excluded until a hardware probe passes.
    tokens=[p for p in tokens if p.stem!='nguynlahhqun']
    if args.owner:tokens=[p for p in tokens if p.stem==args.owner]
    old=ROOT.parent/'fl_dagsnet_veremi_v2/runs/aligned-v2-inventory.json'
    cache=json.loads(old.read_text()) if old.exists() else {}
    def inspect(p):
        owner=p.name.removesuffix('.mcp-token')
        try:
            return owner,d.checked_inventory(owner,p.read_text().strip(),cache.get(owner,{}).get('records',{}))
        except Exception:return owner,None
    with ThreadPoolExecutor(max_workers=4) as pool:
        snapshots=dict(pool.map(inspect,tokens))
    inventory_name=f'10k-capacity-{args.owner}.json' if args.owner else '10k-capacity-inventory.json'
    (ROOT/'runs'/inventory_name).write_text(json.dumps({o:{k:v for k,v in s.items() if k!='api'} if s else None for o,s in snapshots.items()},indent=2))
    for s in snapshots.values():
        if s:known.update(ref.split('/',1)[1] for ref in s['records'])
    methods=('fedavg','fedprox','fd_ids','afpha','fedproto','fedtgp','tinyproto','apfed','lwfednids','pfedes','nilm','perfedskd','v2x_htfl')
    jobs=iter((model,method,seed) for method in methods for seed in (41,42,43)
              for model in ('tabm','sae','mlp','cnn-bigru-attention','dagsnet','bert')
              if f'{model}-10k-fl-{method.replace("_","-")}-s{seed}' not in known)
    for owner,snap in snapshots.items():
        if not snap:continue
        while snap['active']<2:
            available=min(snap['free_hours'],d.quota(snap['api']))
            session_hours=min(args.session_hours, int(max(0,available-0.25)*10)/10)
            if session_hours<1.0:break
            job=next(jobs,None)
            if job is None:return
            model,method,seed=job
            slug=f'{model}-10k-fl-{method.replace("_","-")}-s{seed}';ref=f'{owner}/{slug}'
            if model in ('dagsnet','bert'):
                builder='scripts/gen_notebook.py' if model=='dagsnet' else 'bert/scripts/gen_notebook.py'
                cmd=[sys.executable,builder,'--owner',owner,'--slug',slug,'--method',method,
                     '--max-hours',str(session_hours),'--set',f'seed={seed}']
                if model=='dagsnet':cmd+=['--no-wandb']
            else:
                cmd=[sys.executable,'scripts/build_tabm_fl.py','--owner',owner,'--slug',slug,
                     '--method',method,'--backbone',model,'--seed',str(seed),'--max-hours',str(session_hours)]
            subprocess.run(cmd,cwd=ROOT,check=True)
            folder=ROOT/('bert/notebooks' if model=='bert' else 'notebooks')/slug
            notebook=folder/f'{slug}.ipynb';nb=nbformat.read(notebook,as_version=4);nbformat.validate(nb)
            for cell in nb.cells:
                if cell.cell_type=='code':ast.parse(cell.source)
            meta=json.loads((folder/'kernel-metadata.json').read_text())
            assert meta['id']==ref and meta['is_private'] and meta['machine_shape']=='NvidiaTeslaT4'
            assert meta['dataset_sources']==['odixe0502/veremi-nextgen-v4-scaled-10k-clients']
            entry=dict(slug=slug,ref=ref,model=model,method=method,seed=seed,state='reserved',
                       session_hours=session_hours,sha256=hashlib.sha256(notebook.read_bytes()).hexdigest())
            ledger.append(entry);save()
            try:
                api=snap['api'];reply=d.guarded_push(owner, api, str(folder),timeout=str(int(session_hours*3600)))
                assert d.accepted(reply,ref)
                entry.update(state='submitted',version=d.confirm_submission(api,ref,folder))
                entry['status']=d.read_call(lambda:api.kernels_status(ref)).status.name
                snap['active']+=1;snap['free_hours']-=session_hours+0.25
            except Exception as exc:
                entry.update(state='review',error=type(exc).__name__);snap['active']=2
            save();print(json.dumps(entry),flush=True)

if __name__=='__main__':main()
