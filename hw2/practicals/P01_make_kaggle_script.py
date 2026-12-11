"""Wrap P01_DD_ZOO.ipynb into a Kaggle *script* kernel that executes it with nbconvert
and returns the executed .ipynb + artifacts/.

Usage:
  python3 P01_make_kaggle_script.py P01_DD_ZOO.ipynb artifacts/p01/kaggle

Then (when auth works):
  python3 -m kaggle kernels push -p artifacts/p01/kaggle
  python3 -m kaggle kernels status alinikkhah2001/spml-hw2-p01-dd-zoo
  python3 -m kaggle kernels output alinikkhah2001/spml-hw2-p01-dd-zoo -p artifacts/p01/kaggle_out
"""
import base64, json, os, sys

nbp, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
b = base64.b64encode(open(nbp, "rb").read()).decode()
RB_DATASET = "alinikkhah2001/spml-gowal-r18-ddpm-100m"
script = f'''import base64, glob, os, subprocess, sys, shutil, time
from pathlib import Path
os.chdir("/kaggle/working")
open("P01_DD_ZOO.ipynb", "wb").write(base64.b64decode("""{b}"""))
# Seed RobustBench teacher checkpoint from the attached dataset (avoids GDrive quota).
_rb = Path("models/cifar10/Linf")
_rb.mkdir(parents=True, exist_ok=True)
_rb_ckpt = _rb / "Gowal2021Improving_R18_ddpm_100m.pt"
if not _rb_ckpt.is_file():
    _cands = sorted(glob.glob("/kaggle/input/**/Gowal2021Improving_R18_ddpm_100m.pt", recursive=True))
    if not _cands:
        raise FileNotFoundError("RobustBench teacher .pt not found under /kaggle/input (attach {RB_DATASET})")
    shutil.copy2(_cands[0], _rb_ckpt)
    print("seeded RobustBench checkpoint", _rb_ckpt, "from", _cands[0])
# Install RobustBench before nbconvert so the notebook !pip cell is a no-op if already installed.
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q",
                       "git+https://github.com/RobustBench/robustbench.git"])
t0 = time.time()
r = subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                    "--ExecutePreprocessor.timeout=-1", "--ExecutePreprocessor.kernel_name=python3",
                    "--output", "P01_DD_ZOO_executed.ipynb", "P01_DD_ZOO.ipynb"])
# Keep the executed notebook + artifacts/; drop the raw input and the CIFAR download cache.
os.remove("P01_DD_ZOO.ipynb")
shutil.rmtree("data", ignore_errors=True)
print("nbconvert return code", r.returncode, "wall %.0fs" % (time.time() - t0))
if r.returncode != 0:
    sys.exit(r.returncode)
print("executed notebook written; artifacts:")
for root, _, files in os.walk("artifacts"):
    for fn in sorted(files):
        p = os.path.join(root, fn)
        print(" ", p, "%.2f MB" % (os.path.getsize(p) / 1e6))
'''
code_file = "spml-hw2-p01-dd-zoo.py"
open(f"{outdir}/{code_file}", "w").write(script)
json.dump({
    "id": "alinikkhah2001/spml-hw2-p01-dd-zoo",
    "title": "SPML HW2 P01 DD ZOO",
    "code_file": code_file,
    "language": "python",
    "kernel_type": "script",
    "is_private": "true",
    "enable_gpu": "true",
    "enable_tpu": "false",
    "enable_internet": "true",
    "dataset_sources": [RB_DATASET],
    "competition_sources": [],
    "kernel_sources": [],
    "model_sources": [],
}, open(f"{outdir}/kernel-metadata.json", "w"), indent=2)
print("wrote", outdir, "code_file size", os.path.getsize(f"{outdir}/{code_file}"))
