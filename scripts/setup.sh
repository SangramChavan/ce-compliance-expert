#!/usr/bin/env bash
# Sets up the tools the scripts need. Review before running: it installs packages.
#  - KiCad 7+ from your OS's official repository (gives kicad-cli and the pcbnew Python module).
#    Ubuntu/Debian: sudo apt-get install -y kicad poppler-utils    (tested: Ubuntu, KiCad 7.0.11)
#    Windows/macOS: install KiCad from kicad.org; use the Python that ships with KiCad for convert_native.py.
#  - A virtualenv with the Python packages in requirements.txt. --system-site-packages lets the
#    venv also import pcbnew when KiCad's module is installed system-wide.
set -euo pipefail
VENV=${VENV:-/opt/cevenv}
command -v kicad-cli >/dev/null || echo "WARNING: kicad-cli not found. KiCad-based steps (DRC, exports, native import, schematic netlist) will be unavailable."
python3 -m venv --system-site-packages "$VENV"
"$VENV/bin/pip" install -r "$(dirname "$0")/requirements.txt"
"$VENV/bin/python" -c "import kiutils, gerbonara, shapely, matplotlib, openpyxl; print('python packages OK')"
python3 -c "import pcbnew; print('pcbnew', pcbnew.GetBuildVersion())" || echo "pcbnew module not importable: convert_native.py and the pcbnew backend need it (kiutils fallback still works for .kicad_pcb)."
