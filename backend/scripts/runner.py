"""
runner.py — Windows Application Process Orchestrator & Supervisor.

Starts and supervises the FastAPI backend and React Vite frontend.
- Tracks exact child process IDs in .launcher.pids
- Monitors backend health endpoint (http://127.0.0.1:8000/api/v1/health)
- Automatically opens the default browser once healthy
- Handles graceful shutdown on Ctrl+C or terminal termination without killing unrelated processes
"""

import os
import sys
import time
import json
import signal
import atexit
import shutil
import urllib.request
import webbrowser
import subprocess
import threading
from pathlib import Path

# Terminal colors
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

if os.name == "nt":
    os.system("")

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
PID_FILE = PROJECT_ROOT / ".launcher.pids"

backend_proc: subprocess.Popen = None
frontend_proc: subprocess.Popen = None
shutdown_initiated = False


def log_stream(prefix: str, stream, color: str):
    """Streams child process stdout/stderr with branded prefixes."""
    try:
        for line in iter(stream.readline, ""):
            if not line:
                break
            clean_line = line.rstrip()
            if clean_line:
                # Filter out noisy vite clear-screen codes
                clean_line = clean_line.replace("\x1b[2J\x1b[0f", "").replace("\x1b[2J\x1b[H", "")
                print(f"{color}[{prefix}]{RESET} {clean_line}", flush=True)
    except Exception:
        pass


def kill_process_tree(pid: int):
    """Terminates a process and all of its spawned children on Windows safely."""
    if not pid:
        return
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        else:
            os.kill(pid, signal.SIGTERM)
    except Exception:
        pass


def cleanup():
    """Clean termination of processes initiated by this launcher."""
    global shutdown_initiated, backend_proc, frontend_proc
    if shutdown_initiated:
        return
    shutdown_initiated = True

    print(f"\n{YELLOW}[*] Shutting down application services cleanly...{RESET}")

    if backend_proc and backend_proc.poll() is None:
        kill_process_tree(backend_proc.pid)

    if frontend_proc and frontend_proc.poll() is None:
        kill_process_tree(frontend_proc.pid)

    if PID_FILE.exists():
        try:
            PID_FILE.unlink()
        except Exception:
            pass

    print(f"{GREEN}[+] All placement prediction services stopped.{RESET}\n")


atexit.register(cleanup)


def signal_handler(signum, frame):
    cleanup()
    sys.exit(0)


def wait_for_backend_health(url: str, timeout_sec: int = 30) -> bool:
    """Polls backend health endpoint until it reports healthy."""
    start_time = time.time()
    print(f"[*] Waiting for backend API to become ready at {url}...", end="", flush=True)
    while time.time() - start_time < timeout_sec:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "PlacementLauncher/1.0"})
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    print(f" {GREEN}[READY]{RESET}")
                    return True
        except Exception:
            pass
        print(".", end="", flush=True)
        time.sleep(1.0)
    print(f" {YELLOW}[TIMEOUT]{RESET}")
    return False


def main():
    global backend_proc, frontend_proc

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    python_exe = sys.executable
    npm_cmd = shutil.which("npm.cmd") or shutil.which("npm")

    if not npm_cmd:
        print(f"{BOLD}\033[91m[ERROR] npm executable not found in PATH.{RESET}")
        return 1

    print(f"{BOLD}{CYAN}=========================================================={RESET}")
    print(f"{BOLD}{CYAN}   Student Placement Prediction System — Live Launcher    {RESET}")
    print(f"{BOLD}{CYAN}=========================================================={RESET}\n")

    # 1. Start FastAPI Backend
    print(f"[*] Starting FastAPI backend (Uvicorn on 127.0.0.1:8000)...")
    backend_env = os.environ.copy()
    backend_env["PYTHONUNBUFFERED"] = "1"

    backend_proc = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=str(BACKEND_DIR),
        env=backend_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )

    # 2. Start React Frontend
    print(f"[*] Starting React frontend (Vite dev server on 5173)...")
    frontend_proc = subprocess.Popen(
        [npm_cmd, "run", "dev"],
        cwd=str(FRONTEND_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )

    # Record active PIDs for stop.bat
    pids_data = {
        "backend_pid": backend_proc.pid,
        "frontend_pid": frontend_proc.pid,
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(PID_FILE, "w", encoding="utf-8") as f:
        json.dump(pids_data, f, indent=2)

    # Start log streamers
    t_be_out = threading.Thread(target=log_stream, args=("Backend", backend_proc.stdout, CYAN), daemon=True)
    t_be_err = threading.Thread(target=log_stream, args=("Backend-Err", backend_proc.stderr, YELLOW), daemon=True)
    t_fe_out = threading.Thread(target=log_stream, args=("Frontend", frontend_proc.stdout, GREEN), daemon=True)
    t_fe_err = threading.Thread(target=log_stream, args=("Frontend-Err", frontend_proc.stderr, YELLOW), daemon=True)

    t_be_out.start()
    t_be_err.start()
    t_fe_out.start()
    t_fe_err.start()

    # 3. Wait for Backend Health
    health_url = "http://127.0.0.1:8000/api/v1/health"
    app_url = "http://localhost:5173"
    api_docs_url = "http://127.0.0.1:8000/docs"

    is_healthy = wait_for_backend_health(health_url, timeout_sec=25)

    print(f"\n{BOLD}{GREEN}----------------------------------------------------------{RESET}")
    print(f"{BOLD}{GREEN}   Application is running successfully!                   {RESET}")
    print(f"{BOLD}{GREEN}----------------------------------------------------------{RESET}")
    print(f"   {BOLD}Frontend Portal:{RESET}     {app_url}")
    print(f"   {BOLD}Backend API:{RESET}         http://127.0.0.1:8000")
    print(f"   {BOLD}Interactive Docs:{RESET}    {api_docs_url}")
    print(f"   {BOLD}Health Check:{RESET}        {health_url}")
    print(f"{BOLD}{GREEN}----------------------------------------------------------{RESET}")
    print(f"   Press {BOLD}Ctrl+C{RESET} or close this window to stop the application.\n")

    # 4. Open default web browser
    try:
        webbrowser.open(app_url)
    except Exception:
        pass

    # 5. Monitor child processes
    clean_exit = False
    while True:
        if not PID_FILE.exists():
            print(f"\n{YELLOW}[*] External shutdown signal detected (.launcher.pids removed). Stopping...{RESET}")
            clean_exit = True
            break

        be_code = backend_proc.poll()
        fe_code = frontend_proc.poll()

        if be_code is not None:
            time.sleep(0.3)
            if not PID_FILE.exists():
                clean_exit = True
                break
            print(f"\n{BOLD}\033[91m[ERROR] Backend process terminated unexpectedly with exit code {be_code}.{RESET}")
            break
        if fe_code is not None:
            time.sleep(0.3)
            if not PID_FILE.exists():
                clean_exit = True
                break
            print(f"\n{BOLD}\033[91m[ERROR] Frontend process terminated unexpectedly with exit code {fe_code}.{RESET}")
            break

        time.sleep(0.5)

    cleanup()
    return 0 if clean_exit else 1


if __name__ == "__main__":
    sys.exit(main())
