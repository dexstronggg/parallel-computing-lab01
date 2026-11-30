"""Measure the actual lab functions on data already loaded by rank zero."""

import csv
from argparse import ArgumentParser
from operator import matmul
from pathlib import Path

import numpy as np
from mpi4py import MPI

import parallel_scatterv
import parallel_send_recv
from common import read_problem
from sequential import sequential_mat_vec_mult


def main():
    parser = ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    comm = MPI.COMM_WORLD
    matrix = vector = reference = None
    if comm.rank == 0:
        matrix, vector = read_problem(args.data)
        reference = matrix @ vector

    methods = [("send_recv", parallel_send_recv.multiply),
               ("scatterv", parallel_scatterv.multiply)]
    if comm.size == 1:
        methods.extend([
            ("loops", lambda c, a, x: sequential_mat_vec_mult(a, x)),
            ("numpy", lambda c, a, x: matmul(a, x)),
        ])

    samples = []
    # Rotate method order so no method always runs first.
    for trial in range(12):
        shift = trial % len(methods)
        for name, multiply in methods[shift:] + methods[:shift]:
            repeats = 10 if name == "loops" else 100
            comm.Barrier()
            start = MPI.Wtime()
            for _ in range(repeats):
                result = multiply(comm, matrix, vector)
            elapsed = MPI.Wtime() - start
            slowest = comm.reduce(elapsed, op=MPI.MAX, root=0)
            valid = True
            if comm.rank == 0:
                error = np.max(np.abs(result - reference))
                valid = np.allclose(result, reference, rtol=1e-12, atol=1e-12)
                if trial >= 3:
                    samples.append((name, comm.size, trial - 2, repeats,
                                    slowest / repeats, error))
            if not comm.bcast(valid, root=0):
                raise SystemExit(f"Result mismatch in {name}")

    if comm.rank == 0:
        with args.output.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("method", "p", "trial", "batch", "seconds",
                             "max_abs_error"))
            writer.writerows(samples)


if __name__ == "__main__":
    main()
