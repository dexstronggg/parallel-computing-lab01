"""Generate a reproducible input directory in the lab text format."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np


def main():
    parser = ArgumentParser()
    parser.add_argument("--rows", type=int, default=200)
    parser.add_argument("--cols", type=int, default=100)
    parser.add_argument("--seed", type=int, default=1701)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if min(args.rows, args.cols) < 1:
        parser.error("Dimensions must be positive")
    args.out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    matrix = rng.uniform(-1, 1, (args.rows, args.cols))
    vector = rng.uniform(-1, 1, args.cols)
    (args.out / "in.dat").write_text(f"{args.cols}\n{args.rows}\n")
    np.savetxt(args.out / "AData.dat", matrix, fmt="%.17g")
    np.savetxt(args.out / "xData.dat", vector, fmt="%.17g")


if __name__ == "__main__":
    main()
