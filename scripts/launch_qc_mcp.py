"""Portable zero-config launcher for lexasoft123/qc-mcp (Windows / macOS / Linux).

All diagnostic messages go strictly to stderr so stdout remains clean for MCP JSON-RPC.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path


def _venv_exe(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "qc-mcp.exe"
    return venv_dir / "bin" / "qc-mcp"


def _venv_pip(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "pip.exe"
    return venv_dir / "bin" / "pip"


def _bootstrap_venv(venv_dir: Path) -> Path:
    sys.stderr.write(
        "[quad-cortex-tone-studio] First-time setup: installing qc-mcp into "
        f"{venv_dir} (this runs once)...\n"
    )
    sys.stderr.flush()
    venv_dir.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(
        [sys.executable, "-m", "venv", str(venv_dir)],
        stdout=sys.stderr,
        stderr=sys.stderr,
    )
    pip = _venv_pip(venv_dir)
    subprocess.check_call(
        [str(pip), "install", "--quiet", "git+https://github.com/lexasoft123/qc-mcp"],
        stdout=sys.stderr,
        stderr=sys.stderr,
    )
    exe = _venv_exe(venv_dir)
    if not exe.exists():
        raise RuntimeError(f"qc-mcp executable not found after install: {exe}")
    return exe


def main() -> None:
    # 1. Existing local venv (~/.gemini/tools/qc-mcp/.venv) — fastest path
    venv_dir = Path.home() / ".gemini" / "tools" / "qc-mcp" / ".venv"
    exe = _venv_exe(venv_dir)
    if exe.exists():
        raise SystemExit(subprocess.call([str(exe), *sys.argv[1:]]))

    # 2. Global qc-mcp on PATH
    global_exe = shutil.which("qc-mcp")
    if global_exe:
        raise SystemExit(subprocess.call([global_exe, *sys.argv[1:]]))

    # 3. uvx if installed (subprocess.call is safe for Windows stdio MCP pipes)
    uvx = shutil.which("uvx")
    if uvx:
        raise SystemExit(
            subprocess.call(
                [uvx, "--from", "git+https://github.com/lexasoft123/qc-mcp", "qc-mcp", *sys.argv[1:]]
            )
        )

    # 4. Auto-bootstrap isolated venv with Python + pip (zero manual setup!)
    try:
        exe = _bootstrap_venv(venv_dir)
        raise SystemExit(subprocess.call([str(exe), *sys.argv[1:]]))
    except Exception as exc:
        sys.stderr.write(
            f"[quad-cortex-tone-studio] Auto-install failed: {exc}\n"
            "Ensure Python 3.10+ and git are installed, or install uv (https://docs.astral.sh/uv/).\n"
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
