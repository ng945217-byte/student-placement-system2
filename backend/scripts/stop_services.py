"""
stop_services.py — Safe Service Shutdown Utility.

Terminates only the background processes started by the Student Placement
Prediction System launcher, without terminating unrelated Node or Python processes.
"""

import os
import sys
import json
import subprocess
from pathlib import Path

GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

if os.name == "nt":
    os.system("")

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
PID_FILE = PROJECT_ROOT / ".launcher.pids"


def kill_pid(pid: int, name: str):
    if not pid:
        return
    print(f"[*] Stopping {name} (PID: {pid})...")
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        else:
            os.kill(pid, 15)
        print(f"    {GREEN}[OK]{RESET} {name} stopped.")
    except Exception as e:
        print(f"    {YELLOW}[WARN]{RESET} Could not terminate PID {pid}: {e}")


def main():
    print(f"\n{BOLD}{CYAN}=== Stopping Student Placement Prediction System ==={RESET}\n")

    stopped_any = False

    if PID_FILE.exists():
        try:
            with open(PID_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            be_pid = data.get("backend_pid")
            fe_pid = data.get("frontend_pid")

            if be_pid:
                kill_pid(be_pid, "FastAPI Backend")
                stopped_any = True
            if fe_pid:
                kill_pid(fe_pid, "React Vite Frontend")
                stopped_any = True

            PID_FILE.unlink()
        except Exception as e:
            print(f"{YELLOW}[WARN] Could not parse PID file: {e}{RESET}")

    if not stopped_any:
        print(f"[*] No active launcher PID file found at {PID_FILE}.")
        print(f"    Services may already be stopped.")
    else:
        print(f"\n{BOLD}{GREEN}[SUCCESS] All application services have been cleanly stopped.{RESET}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
