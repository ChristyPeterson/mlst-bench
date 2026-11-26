#!/usr/bin/env python3
import yaml, subprocess, argparse, pathlib, shlex


def load_cfg(path):
    return yaml.safe_load(open(path))


def run_one(cfg, tool, ds, threads, dry_run=False):
    g = cfg["global"]
    out = pathlib.Path(g["output_dir"])
    tmp = out / f"tmp_{tool['name']}_{ds['name']}_t{threads}"
    tmp.mkdir(parents=True, exist_ok=True)

    variant = tool.get("variant", "int")
    files = ds["variants"][variant]
    cmd_str = tool["command"].format(
        profiles=files["profiles"],
        matrix=files.get("matrix", ""),
        query=files.get("query", ""),
        threads=threads,
        thread_flag=tool.get("thread_flag", ""),
        thresholds=g.get("thresholds", ""),
        tmp=tmp,
        sif=tool.get("sif", ""),
    )
    tag = f"{tool['name']}|{tool['stage']}|{ds['name']}|t={threads}"
    json_out = out / f"{tool['name']}_{ds['name']}_t{threads}.json"

    hf = [
        "hyperfine",
        "--warmup",
        str(g.get("warmup", 1)),
        "--runs",
        str(ds["runs"]),
        "--ignore-failure",
        "--shell",
        "default",
        "--prepare",
        f"rm -rf {tmp} && mkdir -p {tmp}",
        "--command-name",
        tag,
        "--export-json",
        str(json_out),
        cmd_str,
    ]
    if g.get("timeout"):
        hf[1:1] = ["--timeout", str(g["timeout"])]

    # quote every arg so the tag's '|' and the command's redirects survive the shell
    hf_str = " ".join(shlex.quote(a) for a in hf)

    if dry_run:
        print("DRY RUN:", hf_str)
        return

    try:
        subprocess.run(hf_str, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        with open(out / "failures.log", "a") as fh:
            fh.write(f"FAILED: {tag} (exit {e.returncode})\n")
        print(f"[skip] {tag} failed, continuing")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="00_src/bench_config.yaml")
    ap.add_argument(
        "--tier",
        default="all",
        help="small | large | all (or any tier defined in config)",
    )
    ap.add_argument("--tool", default=None, help="only run this tool (by name)")
    ap.add_argument(
        "--stage",
        default=None,
        help="only run tools in this stage (distance | clustering | pipeline | query)",
    )
    ap.add_argument(
        "--dataset", default=None, help="only run this dataset (by name, e.g. 100)"
    )
    ap.add_argument(
        "--threads",
        type=int,
        default=None,
        help="override thread sweep with a single value",
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="print commands without executing"
    )
    args = ap.parse_args()

    cfg = load_cfg(args.config)
    out = pathlib.Path(cfg["global"]["output_dir"])
    out.mkdir(parents=True, exist_ok=True)

    datasets = cfg["datasets"]
    if args.tier != "all":
        datasets = [d for d in datasets if d.get("tier") == args.tier]
    if args.dataset:
        datasets = [d for d in datasets if d["name"] == args.dataset]
    if not datasets:
        raise SystemExit("No datasets match the given filters")

    tools = cfg["tools"]
    if args.stage:
        tools = [t for t in tools if t.get("stage") == args.stage]
    if args.tool:
        tools = [t for t in tools if t["name"] == args.tool]
        if not tools:
            raise SystemExit(f"No tool named '{args.tool}'")

    for tool in tools:
        if args.threads is not None:
            threads_list = [args.threads]
        elif tool.get("supports_threads"):
            threads_list = cfg["thread_sweep"]
        else:
            threads_list = [1]
        for ds in datasets:
            for t in threads_list:
                run_one(cfg, tool, ds, t, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
