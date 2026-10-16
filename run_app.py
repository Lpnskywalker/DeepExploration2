"""Development launcher that does not require installing the package."""

import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent


def _use_project_python() -> None:
    """Restart with the local environment when an editor selects system Python."""
    if os.environ.get("DEEP_EXPLORATION_USE_CURRENT_PYTHON") == "1":
        return
    scripts = "Scripts" if os.name == "nt" else "bin"
    executable = "python.exe" if os.name == "nt" else "python"
    project_python = ROOT / ".venv" / scripts / executable
    if not project_python.is_file():
        return
    try:
        already_using_project_python = os.path.samefile(sys.executable, project_python)
    except OSError:
        already_using_project_python = Path(sys.executable).resolve() == project_python.resolve()
    if not already_using_project_python:
        os.execv(str(project_python), [str(project_python), str(Path(__file__).resolve()), *sys.argv[1:]])


if __name__ == "__main__":
    _use_project_python()


sys.path.insert(0, str(ROOT / "src"))

from deep_explorer.app import main


if __name__ == "__main__":
    main()
