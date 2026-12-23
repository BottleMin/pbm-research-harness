"""
check_env.py — what this machine can do for the figure workflow, and what to install.

    python check_env.py            # run with the SAME interpreter that will run the figure scripts

Required for plotting / image grids : matplotlib, numpy, Pillow
Optional (better checks)            : pdfplumber (text sizes), pypdf (size/fonts/images),
                                      poppler-utils (pdffonts, pdfinfo, pdfimages, pdftotext)
Optional (PGFPlots route)           : pdflatex with pgfplots

    python check_env.py --install  # also install what's missing (pip, user-space, no sudo)

--install adds only what is missing — required packages plus the pure-Python checker extras —
into this interpreter's environment, and never upgrades anything already installed: every
installed package is pinned with a constraints file, so e.g. a numpy that torch depends on stays
exactly as it is. If the environment refuses pip (PEP 668 "externally managed" system Python, or
no write permission), it retries with --user, then falls back to a dedicated venv at
~/.venvs/ai-figures (with access to the system packages) and prints the python to use.
System packages (poppler, LaTeX) are never installed automatically; they're optional.

Exit code 1 if a required package is still missing, so the caller knows plotting won't run.
"""
from __future__ import annotations

import importlib
import os
import tempfile
import shutil
import subprocess
import sys

REQUIRED = [("matplotlib", "matplotlib"), ("numpy", "numpy"), ("PIL", "pillow")]
OPTIONAL = [("pdfplumber", "pdfplumber", "accurate text-size check"),
            ("pypdf", "pypdf", "page size / font / image checks without poppler")]
POPPLER = ["pdffonts", "pdfinfo", "pdfimages", "pdftotext"]


def _version(mod):
    try:
        m = importlib.import_module(mod)
        return getattr(m, "__version__", "installed")
    except Exception:
        return None


def _pip(python, pkgs, extra=()):
    """pip install only `pkgs`, pinning everything already installed so nothing gets upgraded."""
    freeze = subprocess.run([python, "-m", "pip", "freeze", "--all"], capture_output=True, text=True).stdout
    pins = [l for l in freeze.splitlines() if "==" in l and not l.startswith(("pip==", "setuptools==", "wheel=="))]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(pins)); cons = f.name
    cmd = [python, "-m", "pip", "install", "--disable-pip-version-check", "-q", "-c", cons, *extra, *pkgs]
    print("  $ " + " ".join(cmd[:4] + ["-c", "<pins of installed packages>"] + list(extra) + list(pkgs)))
    r = subprocess.run(cmd, capture_output=True, text=True)
    os.unlink(cons)
    return r.returncode, (r.stdout + r.stderr)


def install(missing_req, missing_opt):
    """Try: this env -> --user -> dedicated venv. Returns the python that has the packages."""
    py = sys.executable
    pkgs = missing_req + missing_opt
    print(f"\ninstalling into {py}: {' '.join(pkgs)}")
    if subprocess.run([py, "-m", "pip", "--version"], capture_output=True).returncode != 0:
        print("  pip is not available for this interpreter")
    else:
        code, out = _pip(py, pkgs)
        if code == 0:
            return py
        if "externally-managed" not in out and "Permission" not in out and "EnvironmentError" not in out:
            # maybe an optional package failed (e.g. no wheel): retry required ones alone
            if missing_req and missing_opt:
                code, out2 = _pip(py, missing_req)
                if code == 0:
                    print("  (optional checker packages could not be installed; checks will SKIP)")
                    return py
            print("  pip failed:\n" + "\n".join("    " + l for l in out.strip().splitlines()[-6:]))
            if "network" in out.lower() or "connection" in out.lower() or "resolve" in out.lower():
                return None
        if "externally-managed" not in out:
            code, out = _pip(py, pkgs, extra=("--user",))
            if code == 0:
                return py
    venv = os.path.expanduser("~/.venvs/ai-figures")
    vpy = os.path.join(venv, "bin", "python")
    print(f"\nfalling back to a dedicated venv: {venv}")
    if not os.path.exists(vpy):
        r = subprocess.run([py, "-m", "venv", "--system-site-packages", venv], capture_output=True, text=True)
        if r.returncode != 0:
            print("  could not create venv:", r.stderr.strip()[-300:])
            return None
    code, out = _pip(vpy, pkgs)
    if code != 0:
        print("  pip failed in venv:\n" + "\n".join("    " + l for l in out.strip().splitlines()[-6:]))
        return None
    print(f"  -> run the figure scripts with: {vpy}")
    return vpy


def main():
    do_install = "--install" in sys.argv[1:]
    py = sys.executable
    print(f"python: {py} ({sys.version.split()[0]})")
    in_conda = "conda" in py.lower() or "miniforge" in py.lower() or "mamba" in py.lower()

    missing_req = []
    print("\nrequired")
    for mod, pkg in REQUIRED:
        v = _version(mod)
        print(f"  [{'OK  ' if v else 'MISS'}] {pkg:<11} {v or '-'}")
        if not v:
            missing_req.append(pkg)

    missing_opt = []
    print("\noptional (checker)")
    for mod, pkg, why in OPTIONAL:
        v = _version(mod)
        print(f"  [{'OK  ' if v else '----'}] {pkg:<11} {v or '-':<10} {why}")
        if not v:
            missing_opt.append(pkg)
    have_poppler = [t for t in POPPLER if shutil.which(t)]
    print(f"  [{'OK  ' if len(have_poppler) == len(POPPLER) else '----'}] poppler     "
          f"{', '.join(have_poppler) or '-'}")

    if _version("matplotlib"):
        try:
            sys.path.insert(0, __file__.rsplit("/", 1)[0])
            from figstyle import SERIF_CANDIDATES, _first_available
            font = _first_available(SERIF_CANDIDATES)
            times_like = font != "DejaVu Serif"
            print(f"\nfigure font: {font}" + ("" if times_like else
                  "  (no Times-like font found; text will not match the paper — see below)"))
        except Exception as e:  # pragma: no cover
            print(f"\nfigure font: could not determine ({e})")

    tex = shutil.which("pdflatex")
    pgf = False
    if tex and shutil.which("kpsewhich"):
        pgf = bool(subprocess.run(["kpsewhich", "pgfplots.sty"], capture_output=True, text=True).stdout.strip())
    print(f"\nPGFPlots route: pdflatex {'found' if tex else 'missing'}, pgfplots {'found' if pgf else 'missing'}")

    print("\nsuggested commands (use this interpreter so packages land in the right environment):")
    if missing_req:
        if in_conda:
            print(f"  conda install -y {' '.join('pillow' if p == 'pillow' else p for p in missing_req)}"
                  f"   # or: {py} -m pip install {' '.join(missing_req)}")
        else:
            print(f"  {py} -m pip install {' '.join(missing_req)}")
    if missing_opt:
        print(f"  {py} -m pip install {' '.join(missing_opt)}        # optional, pure Python")
    if len(have_poppler) < len(POPPLER):
        print("  sudo apt-get install -y poppler-utils   # or: conda install -c conda-forge poppler  (optional)")
    if not (missing_req or missing_opt) and len(have_poppler) == len(POPPLER):
        print("  nothing to install")

    if do_install and (missing_req or missing_opt):
        target = install(missing_req, missing_opt)
        if target is None:
            print("\nplotting: NOT READY — automatic install failed (see above). Options: install manually, "
                  "or use the PGFPlots route if LaTeX is available.")
            sys.exit(1 if missing_req else 0)
        check = subprocess.run([target, "-c", "import matplotlib, numpy, PIL"], capture_output=True)
        ok = check.returncode == 0
        print(f"\nplotting: {'READY' if ok else 'NOT READY'} with {target}")
        if target != sys.executable and ok:
            print(f"PYTHON_FOR_FIGURES={target}")
        sys.exit(0 if ok else 1)

    status = "READY" if not missing_req else "NOT READY (run again with --install)"
    print(f"\nplotting: {status}")
    sys.exit(1 if missing_req else 0)


if __name__ == "__main__":
    main()
