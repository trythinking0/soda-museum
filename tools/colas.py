"""Regenerate both market-specific wraps without modifying the Blender scenes."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    for script in ("coke.py", "pepsi.py"):
        subprocess.run([sys.executable, Path(__file__).with_name(script)], check=True)
