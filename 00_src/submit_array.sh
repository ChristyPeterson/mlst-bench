#!/bin/bash
#SBATCH --job-name=bench_array
#SBATCH --partition=partition1
#SBATCH --account=user
#SBATCH --output=logs/bench_%A_%a.out
#SBATCH --error=logs/bench_%A_%a.err
#SBATCH --time=1-00:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=126GB
# SBATCH --array=1-10%10      # adjust range to match line count in commands file; %10 = max 10 concurrent

set -euo pipefail

COMMANDS_FILE="${1:-commands.txt}"

mkdir -p logs

# Extract the Nth line (1-indexed) corresponding to this array task
CMD=$(sed -n "${SLURM_ARRAY_TASK_ID}p" "$COMMANDS_FILE")

if [ -z "$CMD" ]; then
  echo "No command found for array task ID ${SLURM_ARRAY_TASK_ID}"
  exit 1
fi

echo "Running task ${SLURM_ARRAY_TASK_ID}: $CMD"
eval "$CMD"
