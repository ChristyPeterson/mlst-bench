# wg and cg MLST Benchmarking Repository README

## Overview

This repository contains scripts and configurations for benchmarking multiple bioinformatics tools performing distance matrix calculations, hierarchical clustering and query reference matching on genomic profiles. The benchmarking pipeline compares tools like BEAVE, cgMLST-dists, profile_dists, genomic address service, GrapeTree, HierCC, and ReporTree across various dataset sizes.

## Prerequisites

- Linux environment
- Singularity/Apptainer for container management
- Conda or similar environment manager
- Python 3.12, with pyyaml (6.0.1) installed
- Hyperfine (performance benchmarking tool)
- Access to HPC cluster (optional, for large-scale runs)
- R (v4.6.2) with the following packages installed:
  - ggplot2 (v4.0.4)
  - dplyr (v1.2.1)
  - tidyr (v1.3.2)
  - scales (v1.4.0)

## Directory Structure

```
├── 00_src/
│   ├── run_hyperfine-bench.py      # Main benchmark orchestration script
│   ├── bench_config.yaml           # Tool and dataset configurations
│   ├── gen_benc-datasets.sh        # Synthetic dataset generation
│   ├── make_profiles.py            # Profile file generation script
│   ├── submit_array.sh             # SLURM job submission script
├── 00_data/
│   ├── int/               # Profile files with integer allele designations
│   ├── str/               # Profile files with string allele designations
└── results/
    └── [benchmark_outputs]/        # Hyperfine results and logs
└── plots/
```

## Quick Start

### 1. Setup Environment

```bash
# Create/activate conda environment with hyperfine
conda activate hyperfine

# Update Rust and cargo (for latest hyperfine with memory reporting)
rustup update stable
cargo install cargo-update
cargo install-update -ag
```

### 2. Pull Container Images

```bash
cd /path/to/repo

# Pull all required tool containers
singularity pull beave.sif docker://quay.io/biocontainers/beave:1.1.0--py313h2362204_1
singularity pull cgmlst-dists.sif docker://quay.io/biocontainers/cgmlst-dists:0.6.0--h87e0c26_0
singularity pull pdists.sif docker://quay.io/biocontainers/profile_dists:1.0.10--pyhdfd78af_0
singularity pull grapetree.sif docker://quay.io/biocontainers/grapetree:2.1--pyh3252c3a_0
singularity pull hiercc.sif docker://quay.io/biocontainers/phiercc:1.24--pyhdfd78af_0
singularity pull reportree_latest.sif docker://quay.io/mdhhs_bioinformatics/reportree:2.6.0-fixed
singularity pull gas.sif docker://quay.io/biocontainers/genomic_address_service:0.3.2--pyhdfd78af_0
```

### 3. Generate Synthetic Test Datasets

The benchmark requires two sets of profile files with different sample naming
conventions. Some tools require string-based sample names (lowercase letters),
while others require integer-based names (see the `bench_config.yaml` or the important notes below to determine a tools requirements).

**To generate string-based profiles** (default):

```bash
bash 00_src/gen_benc-datasets.sh
```

**To generate integer-based profiles**, edit `00_src/make_profiles.py` and
toggle the commented sections in the `makeprofiles()` function to use numeric
sample names instead of generated strings.

This creates datasets of varying sizes (100, 500, 1k, 5k, 10k, 25k, 50k, 100k
samples) for each naming convention.

### 4. Run Benchmarks

#### Command-Line Flags

Flags can be combined as needed:

- `--tool <name>`: Run a specific tool (e.g., `beave-matrix`, `profile_dists`)
- `--stage <name>`: Run all tools in a stage (`distance`, `clustering`, `pipeline`)
- `--dataset <size>`: Dataset size in samples (e.g., `1000`, `5000`)
- `--tier <size>`: Dataset tier (`small`, `medium`, `large`)

#### Examples

**Single Tool with Dataset:**

```bash
00_src/run_hyperfine-bench.py --tool beave-matrix --dataset 1000
00_src/run_hyperfine-bench.py --tool profile_dists --tier large
```

**All Distance Calculation Tools:**

```bash
00_src/run_hyperfine-bench.py --stage distance
```

**All Clustering Tools:**

```bash
00_src/run_hyperfine-bench.py --stage clustering
```

**End-to-End Pipelines:**

```bash
00_src/run_hyperfine-bench.py --stage pipeline
```

## Advanced Usage

### HPC Cluster Execution

#### Prepare Jobs for Submission

```bash
# Generate all benchmark commands as dry-run
00_src/run_hyperfine-bench.py --dry-run > all_benchs.txt
sed -i 's/DRY RUN: //g' all_benchs.txt

# Or specific tools/datasets:
00_src/run_hyperfine-bench.py --tool beave-match --dataset 100000 --dry-run >> commands.txt
```

#### Submit to HPC

```bash
ssh HPC
conda activate hyperfine

# Test with single job
sbatch --array=1-1 00_src/submit_array.sh all_benchs.txt

# Full submission with concurrency limit
sbatch --array=1-296%20 00_src/submit_array.sh all_benchs.txt
```

## Configuration

Edit `00_src/bench_config.yaml` to:

- Add/remove tools
- Configure dataset sizes
- Set thread counts per tool
- Adjust hyperfine parameters (warmups, runs)
- Specify container paths and CLI arguments

## Important Notes

### Profile File Formats

Different tools require different profile formats:

- **Integer format** (`profiles_int/`): cgMLST-dists, some tools
- **String format** (`profiles_str/`): HierCC, ReporTree
- **Profile_dists format** (`profiles/`): Special format for profile_dists

The pipeline automatically uses the correct format per tool.

### Allele Designation

- as some tools will not include 'missing data' Allele IDs start at 1 (not 0)

### Memory Constraints

- Local machines typically max out around 10k-25k samples
- 50k+ datasets require HPC with 126GB+ memory
- Use nodes with larger than disk space to avoid local disk space issues

## Output

Results are stored in `results/` with hyperfine JSON output containing:

- Execution times
- Memory usage
- CPU usage
- Variability metrics

Use `00_src/make_plots.R` (if available) to generate visualizations.

## Troubleshooting

| Issue | Solution |
| ------- | ---------- |
| BEAVE fails with normalized distance | Use hamming distance; ensure thresholds are whole numbers (10, 5) |
| cgMLST-dists returns all zeros | Convert 0s to 2s in profile files |
| HierCC rejects profiles | Use string format (`profiles_str/`) without underscores |
| Memory exhaustion on HPC | Reduce dataset size or increase `--mem` in SLURM script |
| Jobs filling local disk | Submit to larger nodes explicitly with `-w` constraint |
