from __future__ import annotations

import subprocess
import sys


def build_executable() -> None:
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name",
        "ZenStation_v1",
        "--collect-all",
        "customtkinter",
        "--hidden-import",
        "pygame",
        "app.py",
    ]

    print("Running:", " ".join(command))
    subprocess.run(command, check=True)
    print("Build complete. Executable path: dist/ZenStation_v1.exe")


if __name__ == "__main__":
    build_executable()
