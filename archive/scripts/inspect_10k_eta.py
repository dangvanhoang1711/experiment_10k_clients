"""Read live Kaggle logs and estimate completion time for active 10k runs."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/cloud_dispatch"))
import dispatcher as dispatch  # noqa: E402

ACTIVE = dispatch.ACTIVE
ROUND_RE = re.compile(r"(?m)^r(\d{2})\s+.*?train\s+(\d+)s\s+eval\s+(\d+)s")


def stream(owner, ref):
    token = (Path.home() / ".kaggle/accounts" / f"{owner}.mcp-token").read_text().strip()
    api = dispatch.make_api(token)
    for event in api.kernels_logs_stream(ref):
        data = event.get("data", "")
        if re.search(r"(?m)^r\d{2}\s+", data):
            print(data, flush=True)


def capture(items, batch_size=8, seconds=12):
    raw = {}
    for start in range(0, len(items), batch_size):
        processes = []
        for item in items[start:start + batch_size]:
            cmd = [sys.executable, __file__, "--stream", item["owner"], item["ref"]]
            process = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
            )
            processes.append((item["ref"], process))
        time.sleep(seconds)
        for ref, process in processes:
            process.terminate()
            try:
                output, _ = process.communicate(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                output, _ = process.communicate()
            raw[ref] = output or ""
    return raw


def main():
    snapshot = json.loads((ROOT / "runs/10k-active-snapshot.json").read_text())
    items = []
    for owner, account in snapshot.items():
        for ref, record in account["records"].items():
            if record["status"] in ACTIVE:
                items.append({"owner": owner, "ref": ref, **record})

    logs = capture(items)
    now = dt.datetime.now(dt.timezone.utc)
    local = dt.timezone(dt.timedelta(hours=7))
    results = []
    for item in items:
        rows = {}
        for match in ROUND_RE.finditer(logs[item["ref"]]):
            rows[int(match.group(1))] = int(match.group(2)) + int(match.group(3))
        started = dt.datetime.fromisoformat(item["last_run_time"]).replace(tzinfo=dt.timezone.utc)
        cap_left = max(0, 11.5 - (now - started).total_seconds() / 3600)
        result = {
            "owner": item["owner"],
            "ref": item["ref"],
            "status": item["status"],
            "cap_left_h": round(cap_left, 2),
            "round": None,
            "sec_per_round": None,
            "eta_h": None,
            "eta_local": None,
        }
        if rows:
            round_no = max(rows)
            seconds = statistics.mean([rows[key] for key in sorted(rows)[-3:]])
            eta = (50 - round_no) * seconds / 3600
            result.update(
                round=round_no,
                sec_per_round=round(seconds),
                eta_h=round(eta, 2),
                eta_local=(now + dt.timedelta(hours=eta)).astimezone(local).strftime("%H:%M"),
            )
        results.append(result)

    report = {"observed_at": dt.datetime.now(local).isoformat(), "runs": results}
    (ROOT / "runs/10k-active-eta.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({"count": len(results), "with_round": sum(x["round"] is not None for x in results)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stream", nargs=2, metavar=("OWNER", "REF"))
    args = parser.parse_args()
    if args.stream:
        stream(*args.stream)
    else:
        main()
