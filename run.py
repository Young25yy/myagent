import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    frontend_dir = Path(__file__).parent / "frontend"
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(frontend_dir / "app.py")],
        check=False,
    )
