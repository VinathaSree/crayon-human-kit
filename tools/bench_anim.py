"""usage: python3 bench_anim.py <module_dir> <out_dir>  - renders work/demo_anim.py (the animation benchmark clip) with that module's figures"""
import os, subprocess, sys
mod, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
work = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "work"))
os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, os.path.join(work, "demo_anim.py"), out], env=dict(os.environ, PYTHONPATH=mod + os.pathsep + work), check=True)
