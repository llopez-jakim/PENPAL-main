"""One class per screen. The screens' looks come from the Qt Designer files in FRONTEND/."""
import sys

from app.paths import FRONTEND_DIR

# The FRONTEND files import each other by bare module name (e.g. "import HomePage").
if FRONTEND_DIR not in sys.path:
    sys.path.append(FRONTEND_DIR)
