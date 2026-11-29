"""Launch six FedAvg seed42 runs with account-scoped inventory and durable ledger."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts/cloud_dispatch'))
import dispatcher as d

def main():
    ledger_path = ROOT/'runs/10k-first-wave.json'
    ledger_path.parent.mkdir(exist_ok=True)
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else []
    pairs = [('tabm','anduyvo06'),('sae','buidinh0303'),('mlp','haivohoanggg'),
             ('cnn-bigru-attention','hibwyli'),('dagsnet','hiulhuy'),('bert','hoangdang1711')]
    def save():
        ledger_path.write_text(json.dumps(ledger,indent=2))
    for model,owner in pairs:
        slug=f'{model}-10k-fl-fedavg-s42'
        if any(r['slug']==slug for r in ledger):
            continue
        token=(Path.home()/'.kaggle/accounts'/f'{owner}.mcp-token').read_text().strip()
        snap=d.inventory(owner,token)
        if snap['active']>=2 or snap['free_hours']<9:
            print('NO_CAPACITY',owner,flush=True);continue
        ref=f'{owner}/{slug}'
        if ref in snap['records']:
            print('EXISTS',ref,flush=True);continue
        if model in ('dagsnet','bert'):
            builder='scripts/gen_notebook.py' if model=='dagsnet' else 'bert/scripts/gen_notebook.py'
            cmd=[sys.executable,builder,'--owner',owner,'--slug',slug,'--method','fedavg',
                 '--max-hours','8','--set','seed=42']
            if model=='dagsnet':cmd+=['--no-wandb']
        else:
            cmd=[sys.executable,'scripts/build_tabm_fl.py','--owner',owner,'--slug',slug,
                 '--method','fedavg','--backbone',model,'--seed','42','--max-hours','8']
        subprocess.run(cmd,cwd=ROOT,check=True)
        folder=ROOT/('bert/notebooks' if model=='bert' else 'notebooks')/slug
        path=folder/f'{slug}.ipynb'
        nb=nbformat.read(path,as_version=4);nbformat.validate(nb)
        for c in nb.cells:
            if c.cell_type=='code':ast.parse(c.source)
        meta=json.loads((folder/'kernel-metadata.json').read_text())
        assert meta['id']==ref and meta['is_private'] and meta['machine_shape']=='NvidiaTeslaT4'
        assert meta['dataset_sources']==['odixe0502/veremi-nextgen-v4-scaled-10k-clients']
        entry=dict(slug=slug,ref=ref,model=model,seed=42,method='fedavg',state='reserved',
                   sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        ledger.append(entry);save()
        try:
            api=snap['api']
            reply=d.guarded_push(owner, api, str(folder),timeout='32400')
            assert d.accepted(reply,ref)
            entry.update(version=d.confirm_submission(api,ref,folder),state='submitted')
            entry['status']=d.read_call(lambda:api.kernels_status(ref)).status.name
        except Exception as exc:
            entry.update(state='review',error=type(exc).__name__)
        save();print(json.dumps(entry),flush=True)

if __name__=='__main__':main()
