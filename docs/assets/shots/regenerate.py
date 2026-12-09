"""Regenerate every PNG in this folder (and docs/assets/hero.png): runs docs/assets/shoot.py, which screenshots
demo/osc-waves/CH2/CH2_notes.html with playwright. Kept beside the images so the folder names its own source.

usage:  python -X utf8 docs/assets/shots/regenerate.py [--only NAME]
"""
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.argv[0] = str(Path(__file__).resolve().parents[1] / "shoot.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
