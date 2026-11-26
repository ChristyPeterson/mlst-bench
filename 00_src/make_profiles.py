#!/usr/bin/env python3
"""
Generate fake allelic profile tables for benchmarking distance utilities.

Creates a tab-separated file with N samples (rows) and M loci (columns).
Each sample has a name "{row_index}_" and an allelic profile where exactly
one locus is incremented per row (wrapping around when rows > columns),
producing predictable pairwise distances for validation.

Usage:
    python make_profiles.py <rows> <columns> <output_file> [-c COMBINATIONS] [-d DELIMITER]

Examples:
    python make_profiles.py 100 500 profiles.tsv
    python make_profiles.py 2000 1000 large_profiles.tsv -d ","

Arguments:
    rows         Number of samples (rows) to generate
    columns      Number of loci (columns) per sample
    output_file  Path to the output TSV file

Options:
    -c, --combinations  Number of replicated output tables (default: 1)
    -d, --delimiter     Column delimiter (default: tab)
"""

import argparse
import itertools
import string


def generate_strings(max_length, charset=string.ascii_lowercase):
    for length in range(1, max_length + 1):
        for s in itertools.product(charset, repeat=length):
            yield "".join(s)


# def makeprofiles(rows: int, cols: int, output_file: str):
#     header = ["sample", *[str(i) for i in range(cols)]]
#     row = [0] * cols
#     of = open(output_file, "w")
#     print(*header, sep="\t", file=of)
#     for r in range(rows):
#         row[r % cols] += 1
#         print(f"{r}_", *row, sep="\t", file=of)
#     of.close()


def makeprofiles(rows: int, cols: int, output_file: str):
    header = ["sample", *[str(i) for i in range(cols)]]
    row = [1] * cols
    names = generate_strings(rows, charset=string.ascii_lowercase)
    with open(output_file, "w") as of:
        print(*header, sep="\t", file=of)
        for r in range(rows):
            row[r % cols] += 1
            name = next(names)
            print(name, *row, sep="\t", file=of)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate fake profiles for testing distance utilities."
    )
    parser.add_argument("rows", type=int, help="Number of rows")
    parser.add_argument("columns", type=int, help="Number of columns")
    parser.add_argument("output_file", type=str, help="Output file path")
    parser.add_argument(
        "-c",
        "--combinations",
        type=int,
        default=1,
        help="Number of replicated output tables",
    )
    parser.add_argument(
        "-d",
        "--delimiter",
        type=str,
        default="\t",
        help="Column delimiter (default: tab)",
    )

    args = parser.parse_args()

    makeprofiles(
        rows=args.rows,
        cols=args.columns,
        output_file=args.output_file,
    )
