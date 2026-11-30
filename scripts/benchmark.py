"""Recreate the raw measurements, summary and figure from the project root."""

import csv
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt


def read_csv(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    out = Path("report")
    out.mkdir(exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1")
    raw = []
    with TemporaryDirectory() as temp:
        data = Path(temp)
        subprocess.run([sys.executable, "scripts/generate_data.py", "--out",
                        temp], check=True, env=env)
        for processes in (1, 2, 4, 8):
            sample = data / f"p{processes}.csv"
            subprocess.run(["mpiexec", "-n", str(processes), sys.executable,
                            "src/measure.py", temp, str(sample)],
                           check=True, env=env, timeout=180)
            raw.extend(read_csv(sample))

    with (out / "measurements.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(raw[0]))
        writer.writeheader()
        writer.writerows(raw)

    grouped = defaultdict(list)
    for row in raw:
        grouped[row["method"], int(row["p"])].append(float(row["seconds"]))
    times = {key: median(values) for key, values in grouped.items()}
    loops, numpy = times["loops", 1], times["numpy", 1]
    with (out / "summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("method", "p", "median_us", "min_us", "max_us",
                         "speedup_loops", "speedup_numpy"))
        for (method, p), values in sorted(grouped.items()):
            duration = times[method, p]
            writer.writerow((method, p, duration * 1e6, min(values) * 1e6,
                             max(values) * 1e6, loops / duration,
                             numpy / duration))

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), layout="constrained")
    counts = [1, 2, 4, 8]
    for ax, base, title in zip(axes, (loops, numpy),
                               ("База — циклы Python",
                                "База — однопоточный NumPy")):
        for name, label, mark in (("send_recv", "Send/Recv", "o"),
                                  ("scatterv", "Scatterv/Gatherv", "s")):
            ax.plot(counts, [base / times[name, p] for p in counts],
                    marker=mark, label=label)
        ax.set(title=title, xlabel="Число MPI-процессов", xticks=counts,
               ylabel="Ускорение относительно базы, раз", ylim=(0, None))
        ax.grid(alpha=0.25)
        ax.legend()
    fig.savefig(out / "speedup.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    main()
