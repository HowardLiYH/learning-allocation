#!/usr/bin/env python3
"""Compile the current manuscript without rewriting sources or running learners."""
from pathlib import Path
import os
import shutil
import subprocess

def main():
    root = Path(__file__).resolve().parents[2]
    source = root / "paper/learning-allocation"
    env = dict(os.environ, LC_ALL="C", LANG="C")
    subprocess.run(["pandoc", "MANUSCRIPT.md", "--standalone", "--citeproc",
                    "--metadata-file=pdf_metadata.yaml", "-o", "MANUSCRIPT.tex"],
                   cwd=source, env=env, check=True)
    subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", "MANUSCRIPT.tex"],
                   cwd=source, env=env, check=True)
    log = (source / "MANUSCRIPT.log").read_text()
    if "Overfull" in log or "undefined" in log:
        raise RuntimeError("Unresolved layout or reference warning")
    for path in [source / "output/pdf/learning-allocation-paper.pdf",
                 root / "site/downloads/learning-allocation-paper.pdf"]:
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / "MANUSCRIPT.pdf", path)
    print("Built the current manuscript; historical evidence and source prose unchanged.")

if __name__ == "__main__":
    main()
