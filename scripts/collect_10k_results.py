"""Collect small committed artifacts and render all completed 10k FL results."""
import json
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/cloud_dispatch'))
import dispatcher as d
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest

KEYS = ['accuracy', 'precision_macro', 'precision_micro', 'precision_weighted',
        'recall_macro', 'recall_micro', 'recall_weighted', 'f1_macro', 'f1_micro', 'f1_weighted']

def collect(job):
    ref = job['ref']
    owner, slug = ref.split('/')
    api = d.make_api((Path.home()/'.kaggle/accounts'/f'{owner}.mcp-token').read_text().strip())
    result = dict(job)
    try:
        result['remote_status'] = d.read_call(lambda: api.kernels_status(ref)).status.name
        if result['remote_status'] != 'COMPLETE':
            return result
        version = d.kernel_metadata(api, ref).current_version_number
        assert version, 'Missing immutable version'
        result['version'] = version
        dest = ROOT/'runs/collected-10k'/owner/slug/f'v{version}'
        dest.mkdir(parents=True, exist_ok=True)
        files = {}
        token = None
        with api.build_kaggle_client() as client:
            while True:
                req = ApiListKernelSessionOutputRequest()
                req.user_name, req.kernel_slug = owner, slug
                req.version_label, req.page_size = f'v{version}', 200
                if token: req.page_token = token
                response = d.read_call(lambda: client.kernels.kernels_api_client.list_kernel_session_output(req))
                files.update({f.file_name:f.url for f in response.files or []})
                token = response.next_page_token
                if not token: break
        for name, url in files.items():
            if Path(name).name not in {'rounds.jsonl','config.json','RUN_STATUS.json','experiment_manifest.json'}:
                continue
            target = dest/name
            assert target.resolve().is_relative_to(dest.resolve())
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.is_file():
                continue  # immutable version already downloaded
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            target.write_bytes(response.content)
        histories = [p for p in dest.rglob('rounds.jsonl') if 'smoke' not in p.relative_to(dest).parts]
        assert len(histories) == 1, 'Missing/ambiguous round history'
        rows = [json.loads(line) for line in histories[0].read_text().splitlines() if line.strip()]
        assert rows and [r['round'] for r in rows] == list(range(1, rows[-1]['round']+1)), 'Round gap/duplicate'
        views = sorted(k[:-len('/accuracy')] for k in rows[-1] if k.endswith('/accuracy'))
        assert views, 'No evaluation view'
        for row in rows:
            for view in views:
                for key in KEYS:
                    assert 0 <= row[f'{view}/{key}'] <= 1, f'Missing/invalid {view}/{key}'
        result.update(rows=rows, views=views, history=str(histories[0].relative_to(ROOT)))
    except Exception as exc:
        result['collection_error'] = type(exc).__name__ + (': '+str(exc) if isinstance(exc, AssertionError) else '')
    print(ref, result.get('remote_status'), len(result.get('rows',[])), result.get('collection_error',''), flush=True)
    return result

def main():
    jobs = []
    for name in ['10k-first-wave.json','10k-next-wave.json','10k-capacity-wave.json']:
        jobs.extend(json.loads((ROOT/'runs'/name).read_text()))
    jobs = list({j['ref']:j for j in jobs}.values())
    if '--local' in sys.argv:
        results = json.loads((ROOT/'runs/10k-collected-results.json').read_text())
        for result in results:
            if result.get('remote_status') != 'COMPLETE': continue
            owner, slug = result['ref'].split('/')
            dest = ROOT/'runs/collected-10k'/owner/slug/f"v{result['version']}"
            histories = [p for p in dest.rglob('rounds.jsonl') if 'smoke' not in p.relative_to(dest).parts]
            if len(histories) != 1: continue
            rows = [json.loads(s) for s in histories[0].read_text().splitlines() if s.strip()]
            views = sorted(k[:-9] for k in rows[-1] if k.endswith('/accuracy'))
            assert [r['round'] for r in rows] == list(range(1,rows[-1]['round']+1))
            assert views and all(0 <= r[v+'/'+k] <= 1 for r in rows for v in views for k in KEYS)
            result.update(rows=rows,views=views,history=histories[0].relative_to(ROOT).as_posix())
            result.pop('collection_error',None)
    else:
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(collect, jobs))
    (ROOT/'runs/10k-collected-results.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    lines = ['# Kết quả FL đơn model — 10.000 client', '',
             'Snapshot UTC: '+datetime.now(timezone.utc).isoformat(), '',
             'Nguồn: artifact Kaggle theo version. COMPLETE chỉ là phiên kết thúc; chỉ lịch sử đủ R1–R50 được ghi đủ 50 round. Các run còn chạy chưa có kết quả cuối.', '',
             'Số liệu 5 chữ số thập phân. Best test là quan sát hậu nghiệm, không dùng chọn checkpoint. accuracy = precision_micro = recall_micro = recall_weighted = f1_micro trong phân loại đơn nhãn.', '',
             'Mỗi ô: Macro F1 ở round cuối; nhãn view phân biệt cách đánh giá. Ô trống: chưa có kết quả xác minh.']
    valid = [r for r in results if r.get('rows') and not r.get('collection_error')]
    valid.sort(key=lambda r:(r['model'],r['method'],r['seed']))
    lookup = {(r['model'], r['method'], r['seed']): r for r in valid}
    methods = ['fedavg', 'fedprox', 'afpha', 'fd_ids', 'apfed', 'lwfednids',
               'canperfl', 'tinyproto', 'pfedes', 'nilm', 'fedtgp', 'perfedskd', 'fedproto', 'v2x_htfl']
    for model in ['dagsnet', 'bert', 'cnn-bigru-attention', 'mlp', 'tabm', 'sae']:
        lines += ['', '## '+model, '', '| Phương pháp | View | Seed 41 | Seed 42 | Seed 43 |', '|---|---|---:|---:|---:|']
        for method in methods:
            views = sorted({v for seed in [41, 42, 43]
                            for v in lookup.get((model, method, seed), {}).get('views', [])}) or ['']
            for view in views:
                cells = []
                for seed in [41, 42, 43]:
                    result = lookup.get((model, method, seed))
                    cells.append(f"{result['rows'][-1][view+'/f1_macro']:.5f}"
                                 if result and view in result['views'] else '')
                lines.append('| '+method+' | '+view+' | '+' | '.join(cells)+' |')
    lines += ['', '## Trạng thái chưa có kết quả xác minh', '', '| Run | Kaggle | Lý do |', '|---|---|---|']
    for result in results:
        if result not in valid:
            lines.append(f"| {result['ref']} | {result.get('remote_status','UNKNOWN')} | {result.get('collection_error','Chưa có artifact COMPLETE')} |")
    for result in valid:
        lines += ['', '## '+result['ref'], '', f"Version: {result['version']}; nguồn: [{result['history']}](../{result['history']}).", '']
        for view in result['views']:
            lines += ['### '+view, '', '| Round | '+' | '.join(KEYS)+' |', '|---|'+'---:|'*len(KEYS)]
            for row in result['rows']:
                lines.append('| '+str(row['round'])+' | '+' | '.join(f"{row[view+'/'+key]:.5f}" for key in KEYS)+' |')
    target = ROOT/'reports/10k-single-model-results.md'
    target.parent.mkdir(exist_ok=True)
    target.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print('REPORT',target,'VERIFIED',len(valid),'R50',sum(r['rows'][-1]['round']==50 for r in valid), flush=True)

if __name__ == '__main__': main()
