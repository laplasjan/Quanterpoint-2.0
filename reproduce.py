"""Run from the extracted source tree. No accounts or external services needed."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

if __name__ == '__main__':
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
    steps = [['-m','unittest','discover','-s','tests','-v'],
             ['experiment.py','--out','reproduction'],
             ['reflections.py','--out','reproduction'],
             ['verify.py','reproduction']]
    for args in steps:
        subprocess.run([sys.executable,*args], cwd=ROOT, env=env, check=True)
    print('Done. New data are in reproduction/. The original results/ are unchanged.')
