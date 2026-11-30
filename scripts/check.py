"""End-to-end checks of data files, both MPI launchers and output order."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np


def execute(command):
    subprocess.run(command, check=True, timeout=90)


def main():
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        for m, n, p in [(7, 5, 4), (8, 3, 4), (2, 3, 4), (1, 1, 1)]:
            if (m, n) == (7, 5):
                data = Path("data")
                expected = [0.5, 1.5, -11, 2.5, 0, 21, -12]
            else:
                data = folder / "input"
                execute([sys.executable, "scripts/generate_data.py", "--out",
                         str(data), "--rows", str(m), "--cols", str(n)])
                matrix = np.loadtxt(data / "AData.dat").reshape(m, n)
                vector = np.loadtxt(data / "xData.dat").reshape(n)
                expected = matrix @ vector
            for method in ("sequential", "parallel_send_recv",
                           "parallel_scatterv"):
                output = folder / f"{method}-{m}-{n}.dat"
                command = [sys.executable, f"src/{method}.py", "--data",
                           str(data), "--output", str(output)]
                if method != "sequential":
                    command = ["mpiexec", "-n", str(p)] + command
                execute(command)
                result = np.loadtxt(output, ndmin=1)
                np.testing.assert_equal(result.shape, (m,))
                np.testing.assert_allclose(result, expected, rtol=1e-12,
                                           atol=1e-12)
            print(f"OK: {m}x{n}, p={p}, all three versions")


if __name__ == "__main__":
    main()
