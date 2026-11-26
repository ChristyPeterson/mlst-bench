#!/usr/bin/env python3
import json, glob, csv, argparse, pathlib

# v2 schema: metrics live under result["summary"][<metric>]["mean"|"stddev"|...]
# Map output column -> (summary_key, stat)
SUMMARY_METRICS = {
    "mean_s": ("time_wall_clock", "mean"),
    "stddev_s": ("time_wall_clock", "stddev"),
    "median_s": ("time_wall_clock", "median"),
    "min_s": ("time_wall_clock", "min"),
    "max_s": ("time_wall_clock", "max"),
    "cpu_s": ("time_cpu", "mean"),
    "mem_peak_bytes": ("memory_peak_resident", "mean"),
}


def parse_tag(name):
    # tool|stage|dataset|t=N
    parts = name.split("|")
    d = {
        "tool": parts[0] if parts else "",
        "stage": parts[1] if len(parts) > 1 else "",
        "dataset": parts[2] if len(parts) > 2 else "",
    }
    d["threads"] = parts[3].split("=")[1] if len(parts) > 3 and "=" in parts[3] else ""
    return d


def get_summary(res, key, stat):
    s = res.get("summary", {}).get(key)
    if isinstance(s, dict):
        return s.get(stat, "")
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", default="03_hyperfine-runs")
    ap.add_argument("--out", default="./merged.csv")
    args = ap.parse_args()

    rows = []
    for f in sorted(glob.glob(str(pathlib.Path(args.results_dir) / "*.json"))):
        try:
            data = json.load(open(f))
        except Exception as e:
            print(f"[warn] skip {f}: {e}")
            continue
        for res in data.get("results", []):
            row = parse_tag(res.get("name", ""))
            row["source_file"] = pathlib.Path(f).name
            for col, (key, stat) in SUMMARY_METRICS.items():
                row[col] = get_summary(res, key, stat)
            codes = [m.get("exit_code") for m in res.get("measurements", [])]
            row["exit_codes"] = ";".join(str(c) for c in codes if c is not None)
            row["failed"] = any(c not in (0, None) for c in codes)
            rows.append(row)

    if not rows:
        raise SystemExit("No results found to merge.")

    cols = (
        ["tool", "stage", "dataset", "threads"]
        + list(SUMMARY_METRICS.keys())
        + ["exit_codes", "failed", "source_file"]
    )
    with open(args.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    print(f"Wrote {len(rows)} rows -> {args.out}")


if __name__ == "__main__":
    main()
