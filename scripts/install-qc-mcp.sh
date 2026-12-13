#!/usr/bin/env bash
set -euo pipefail
INSTALL_DIR="${HOME}/.gemini/tools/qc-mcp"
if [ ! -d "${INSTALL_DIR}" ]; then
  mkdir -p "$(dirname "${INSTALL_DIR}")"
  git clone --depth 1 https://github.com/lexasoft123/qc-mcp "${INSTALL_DIR}"
fi
cd "${INSTALL_DIR}"
python3 -m venv .venv
./.venv/bin/pip install --upgrade pip
./.venv/bin/pip install -e .
echo "qc-mcp installed at ${INSTALL_DIR}/.venv/bin/qc-mcp"
