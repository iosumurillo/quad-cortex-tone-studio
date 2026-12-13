"""Portable zero-config launcher for lexasoft123/qc-mcp (Windows / macOS / Linux).

Automatically provisions an isolated venv and installs qc-mcp on first launch.
Falls back to the GitHub ZIP archive if `git` is not installed, so only Python 3.10+ is required.
All diagnostic messages go strictly to stderr so stdout remains clean for MCP JSON-RPC.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

QC_MCP_GIT_URL = "git+https://github.com/lexasoft123/qc-mcp"
QC_MCP_ZIP_URL = "https://github.com/lexasoft123/qc-mcp/archive/refs/heads/main.zip"


def _venv_exe(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "qc-mcp.exe"
    return venv_dir / "bin" / "qc-mcp"


def _venv_pip(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "pip.exe"
    return venv_dir / "bin" / "pip"


def _check_linux_udev() -> None:
    if sys.platform.startswith("linux"):
        udev_rule = Path("/etc/udev/rules.d/70-quad-cortex.rules")
        if not udev_rule.exists():
            sys.stderr.write(
                "[quad-cortex-tone-studio] Note (Linux): USB-HID permissions may require udev rules:\n"
                "  echo 'SUBSYSTEM==\"hidraw\", ATTRS{idVendor}==\"152a\", MODE=\"0666\"' | "
                "sudo tee /etc/udev/rules.d/70-quad-cortex.rules && "
                "sudo udevadm control --reload-rules && sudo udevadm trigger\n"
            )
            sys.stderr.flush()


def _bootstrap_venv(venv_dir: Path) -> Path:
    sys.stderr.write(
        f"[quad-cortex-tone-studio] First-time setup: installing qc-mcp into {venv_dir} (runs once)...\n"
    )
    sys.stderr.flush()
    venv_dir.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(
        [sys.executable, "-m", "venv", str(venv_dir)],
        stdout=sys.stderr,
        stderr=sys.stderr,
    )
    pip = _venv_pip(venv_dir)
    install_target = QC_MCP_GIT_URL if shutil.which("git") else QC_MCP_ZIP_URL
    subprocess.check_call(
        [str(pip), "install", "--quiet", install_target],
        stdout=sys.stderr,
        stderr=sys.stderr,
    )
    exe = _venv_exe(venv_dir)
    if not exe.exists():
        raise RuntimeError(f"qc-mcp executable not found after install: {exe}")
    return exe


def main() -> None:
    _check_linux_udev()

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
        pkg = QC_MCP_GIT_URL if shutil.which("git") else QC_MCP_ZIP_URL
        raise SystemExit(subprocess.call([uvx, "--from", pkg, "qc-mcp", *sys.argv[1:]]))

    # 4. Auto-bootstrap isolated venv with Python + pip (works even without git or uv!)
    try:
        exe = _bootstrap_venv(venv_dir)
        raise SystemExit(subprocess.call([str(exe), *sys.argv[1:]]))
    except Exception as exc:
        sys.stderr.write(
            f"[quad-cortex-tone-studio] Auto-install failed: {exc}\n"
            "Ensure Python 3.10+ with pip is installed, or install uv (https://docs.astral.sh/uv/).\n"
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
