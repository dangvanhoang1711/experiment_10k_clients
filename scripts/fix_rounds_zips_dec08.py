"""08/12: replace 5 histories in runs/teammate-rounds-10k-dec07 ZIPs with the official run's own history.

- mixed-case2 fedproto s43 / tinyproto s41: the ZIP held another run's file (case1 fedproto s43 a3-h2, tinyproto s41 a3);
  the replay1130 kernel's own training/rounds.jsonl is local and equals the table at R50 exactly.
- BERT pFedES s42/s43: the official resume kernels' histories survive as round_history in
  checkpoints-10k-bert-v1/10k-bert-checkpoint-manifest-42-b6cb9a718ab1.json (R50 equals the table exactly).
- BERT V2X-HTFL s42 (owner 08/12): the official kernel's own history is not retrievable (collaborator account gone, no
  round_history in any checkpoint manifest). Rounds 1-49 come from the same-seed/HP chain already in the ZIP (two such chains
  are bit-identical over R1-R41); round 50 evaluation keys are replaced by the official checkpoint's evaluation
  runs/bert-10k-metrics-dec05/pulls/raven-audit/bert-10k-fl-v2x-htfl-s42/eval_r050.json. Provenance stays in MANIFEST/audit.

    python scripts/fix_rounds_zips_dec08.py <dir with 10k-bert-checkpoint-manifest-42-b6cb9a718ab1.json>
    python scripts/build_run_dossiers.py
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZDIR = ROOT / "runs/teammate-rounds-10k-dec07"
MIXED = {
    "mixed-case2-fedproto-s43": "runs/mixed-10k/case2/fedproto/seed-43/training/ohkazu/mix128-10k-case2-fedproto-s43-replay1130/v1/training/rounds.jsonl",
    "mixed-case2-tinyproto-s41": "runs/mixed-10k/case2/tinyproto/seed-41/training/levanloc1806/mix128-10k-case2-tinyproto-s41-replay1130/v1/training/rounds.jsonl",
}
BERT_MANIFEST = "10k-bert-checkpoint-manifest-42-b6cb9a718ab1.json"
BERT = {"bert-pfedes-s42": ("pfedes", 42), "bert-pfedes-s43": ("pfedes", 43)}


def table_r50(scen, method, seed, view):
    import csv
    for r in csv.DictReader(open(ROOT / f"results/{scen}/results.csv")):
        if r["method"] == method and int(r["seed"]) == seed and r["round"] == "50" and r.get("view", view) == view:
            return float(r["f1_macro"]), float(r["accuracy"])
    raise KeyError((scen, method, seed, view))


def rewrite(zp, repl):
    with zipfile.ZipFile(zp) as z:
        items = {n: z.read(n) for n in z.namelist()}
    man = json.loads(items["MANIFEST.json"])
    for e in man:
        if e["cell"] in repl:
            data, source, match, note = repl[e["cell"]]
            rows = [json.loads(x) for x in data.decode().splitlines() if x.strip()]
            assert [r["round"] for r in rows] == list(range(1, 51)), e["cell"]
            f1, acc = table_r50(e["scenario"], e["method"], e["seed"], e.get("view", "client"))
            last = rows[-1]
            assert abs(last["client/f1_macro"] - f1) < 1e-12 and abs(last["client/accuracy"] - acc) < 1e-12, e["cell"]
            items[e["file"]] = data
            e.update(match=match, source=source, sha256=hashlib.sha256(data).hexdigest(),
                     f1_macro_final=last["client/f1_macro"], accuracy_final=last["client/accuracy"])
            for k in ("history_f1_macro_r50", "history_accuracy_r50"):
                e.pop(k, None)
            e["note"] = note
            print("fixed", e["cell"], source)
    items["MANIFEST.json"] = json.dumps(man, indent=1).encode()
    tmp = zp.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in items.items():
            z.writestr(n, b)
    tmp.replace(zp)


def main():
    repl = {c: ((ROOT / p).read_bytes(), p, "EXACT", "08/12: official replay kernel's own history (was another run's file)")
            for c, p in MIXED.items()}
    rewrite(ZDIR / "10k-mixed-baseline-rounds.zip", repl)
    runs = json.loads((Path(sys.argv[1]) / BERT_MANIFEST).read_text())["runs"]
    repl = {}
    for cell, key in BERT.items():
        r = next(r for r in runs if (r["method"], r["seed"]) == key)
        data = "".join(json.dumps(x) + "\n" for x in r["round_history"]).encode()
        repl[cell] = (data, f"checkpoints-10k-bert-v1/{BERT_MANIFEST}::{r['ref']}/{r['version']}::round_history", "EXACT",
                      "08/12: official resume kernel's round_history from the Release checkpoint manifest")
    v2x = "bert-v2x_htfl-s42"
    with zipfile.ZipFile(ZDIR / "10k-bert-baseline-rounds.zip") as z:
        e = next(x for x in json.loads(z.read("MANIFEST.json")) if x["cell"] == v2x)
        rows = [json.loads(x) for x in z.read(e["file"]).decode().splitlines() if x.strip()]
    ev = ROOT / "runs/bert-10k-metrics-dec05/pulls/raven-audit/bert-10k-fl-v2x-htfl-s42/eval_r050.json"
    off = json.loads(ev.read_text())
    if e["match"] != "R50_OFFICIAL_EVAL":
        assert off["round"] == 50 and rows[-1]["round"] == 50
        rows[-1].update({k: v for k, v in off.items() if k != "round"})
        repl[v2x] = ("".join(json.dumps(r) + "\n" for r in rows).encode(),
                     f"R1-R49: {e['source']}; R50: {ev.relative_to(ROOT)}", "R50_OFFICIAL_EVAL",
                     "R1-R49 from the same-seed/HP chain; R50 = official checkpoint evaluation")
    rewrite(ZDIR / "10k-bert-baseline-rounds.zip", repl)


if __name__ == "__main__":
    main()
