"""Wrap a P03 notebook into a Kaggle *script* kernel that executes it on a fresh kernel with nbconvert
and returns the executed .ipynb + artifacts/.   usage: python3 P03_make_kaggle_script.py NB.ipynb OUTDIR"""
import base64, json, os, sys
nbp, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
b = base64.b64encode(open(nbp, "rb").read()).decode()
script = f'''import base64, os, subprocess, sys, shutil, time
os.chdir("/kaggle/working")
NB = "{b}"
open("P03_BlackBox.ipynb", "wb").write(base64.b64decode(NB))
t0 = time.time()
r = subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                    "--ExecutePreprocessor.timeout=-1", "--ExecutePreprocessor.kernel_name=python3",
                    "--output", "P03_BlackBox_executed.ipynb", "P03_BlackBox.ipynb"])
os.remove("P03_BlackBox.ipynb")
shutil.rmtree("data", ignore_errors=True)
print("nbconvert return code", r.returncode, "wall %.0fs" % (time.time() - t0))
if r.returncode != 0:
    sys.exit(r.returncode)
print("executed notebook written")
'''
open(f"{outdir}/spml-hw2-p03-blackbox.py", "w").write(script)
json.dump({"id": "alinikkhah2001/spml-hw2-p03-blackbox", "title": "SPML HW2 P03 BlackBox", "code_file": "spml-hw2-p03-blackbox.py",
           "language": "python", "kernel_type": "script", "is_private": "true", "enable_gpu": "false", "enable_tpu": "false",
           "enable_internet": "true", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []},
          open(f"{outdir}/kernel-metadata.json", "w"), indent=2)
print("wrote", outdir)
