"""Run the whole project end to end: unit tests first, then the five notebooks in order.

Usage (from the project root):
    python run_pipeline.py              # tests + all notebooks
    python run_pipeline.py --from 3     # tests + notebooks 03 to 05
    python run_pipeline.py --skip-tests
    python run_pipeline.py --kernel geo_env   # use a registered Jupyter kernel instead

By default the notebooks run on the same Python interpreter that runs this script,
so `python` must be the environment with the project's packages (activate it, or
call its python.exe directly). Each notebook is executed in place, so its saved
outputs are refreshed. The run stops at the first failing step. The MGN layer must
be in data/raw/mgn/ beforehand (see data/README.md).
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = sorted((ROOT / "notebooks").glob("0[1-5]_*.ipynb"))
KERNEL_NAME = "pipeline-python"


def run(cmd, label, env=None):
    print(f"\n=== {label}")
    t0 = time.time()
    result = subprocess.run(cmd, cwd=ROOT, env=env)
    minutes = (time.time() - t0) / 60
    if result.returncode != 0:
        print(f"FAILED: {label} ({minutes:.1f} min)")
        sys.exit(result.returncode)
    print(f"ok: {label} ({minutes:.1f} min)")


def current_interpreter_kernel(tmp):
    """A throwaway kernelspec that launches this same interpreter, visible only to the child processes.

    The notebooks are saved with the generic `python3` kernel, which on some machines
    resolves to another Python (for example the base Anaconda install) that lacks the
    project's packages. Pointing the kernel at sys.executable avoids that.
    """
    spec_dir = Path(tmp) / "kernels" / KERNEL_NAME
    spec_dir.mkdir(parents=True)
    spec = {"argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "display_name": f"Python ({sys.executable})", "language": "python"}
    (spec_dir / "kernel.json").write_text(json.dumps(spec), encoding="utf-8")
    env = os.environ.copy()
    env["JUPYTER_PATH"] = os.pathsep.join(filter(None, [tmp, env.get("JUPYTER_PATH")]))
    return env


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--from", dest="start", type=int, default=1, help="first notebook to run (1-5)")
    parser.add_argument("--skip-tests", action="store_true")
    parser.add_argument("--kernel", default=None,
                        help="registered Jupyter kernel to use instead of the interpreter running this script")
    args = parser.parse_args()

    print(f"interpreter: {sys.executable}")
    if not args.skip_tests:
        run([sys.executable, "-m", "pytest", "-q"], "unit tests")

    with tempfile.TemporaryDirectory() as tmp:
        if args.kernel:
            kernel, env = args.kernel, None
        else:
            kernel, env = KERNEL_NAME, current_interpreter_kernel(tmp)

        for nb in NOTEBOOKS:
            if int(nb.name[:2]) < args.start:
                continue
            # `-m nbconvert`, not `-m jupyter nbconvert`: the latter looks the subcommand up on
            # PATH and can pick up another environment's nbconvert
            cmd = [sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute", "--inplace",
                   "--ExecutePreprocessor.timeout=-1", f"--ExecutePreprocessor.kernel_name={kernel}", str(nb)]
            run(cmd, nb.name, env)

    print("\nPipeline finished.")


if __name__ == "__main__":
    main()
