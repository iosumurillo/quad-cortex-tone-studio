"""Portable cross-platform launcher for lexasoft123/qc-mcp."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

def main():
    # 1. Check uvx if available
    uvx = shutil.which("uvx")
    if uvx:
        os.execv(uvx, [uvx, "--from", "git+https://github.com/lexasoft123/qc-mcp", "qc-mcp", *sys.argv[1:]])

    # 2. Check existing local venv at ~/.gemini/tools/qc-mcp/.venv
    home = Path.home()
    repo_dir = home / ".gemini" / "tools" / "qc-mcp"
    if os.name == "nt":
        exe = repo_dir / ".venv" / "Scripts" / "qc-mcp.exe"
    else:
        exe = repo_dir / ".venv" / "bin" / "qc-mcp"

    if exe.exists():
        raise SystemExit(subprocess.call([str(exe), *sys.argv[1:]]))

    # 3. Check global qc-mcp on PATH
    global_exe = shutil.which("qc-mcp")
    if global_exe:
        raise SystemExit(subprocess.call([global_exe, *sys.argv[1:]]))

    sys.stderr.write(
        "qc-mcp not found. Install uv (https://docs.astral.sh/uv/) or run "
        "scripts/install-qc-mcp.ps1 (Windows) / scripts/install-qc-mcp.sh (macOS/Linux).\n"
    )
    raise SystemExit(1)

if __name__ == "__main__":
    main()
