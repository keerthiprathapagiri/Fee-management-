import subprocess
import sys
import time
import socket
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent

# Default ports
BACKEND_PORT = 8000
FRONTEND_PORT = 6500

# Parse command-line arguments
if '--backend-port' in sys.argv:
    idx = sys.argv.index('--backend-port')
    if idx + 1 < len(sys.argv):
        try:
            BACKEND_PORT = int(sys.argv[idx + 1])
        except ValueError:
            print(f"Invalid backend port: {sys.argv[idx + 1]}")
            sys.exit(1)

if '--frontend-port' in sys.argv:
    idx = sys.argv.index('--frontend-port')
    if idx + 1 < len(sys.argv):
        try:
            FRONTEND_PORT = int(sys.argv[idx + 1])
        except ValueError:
            print(f"Invalid frontend port: {sys.argv[idx + 1]}")
            sys.exit(1)

BACKEND_URL = f"http://127.0.0.1:{BACKEND_PORT}"
FRONTEND_URL = f"http://127.0.0.1:{FRONTEND_PORT}/pages/landing.html"


def check_port_in_use(port: int) -> bool:
    """Reliable port check using bind"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", port))
            return False
        except OSError:
            return True


def start_backend() -> subprocess.Popen:
    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'

    return subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(BACKEND_PORT),
            "--reload",
        ],
        cwd=str(PROJECT_ROOT),
        env=env,
    )


def start_frontend() -> subprocess.Popen:
    return subprocess.Popen(
        [
            sys.executable,
            "-m",
            "http.server",
            str(FRONTEND_PORT),
            "--bind",
            "127.0.0.1",
        ],
        cwd=str(PROJECT_ROOT),
    )


def stop_process(proc):
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    backend_proc = None
    frontend_proc = None

    try:
        print("Starting BITS Fee Portal servers...")
        print(f"Backend: {BACKEND_PORT}, Frontend: {FRONTEND_PORT}")

        # Check ports
        if check_port_in_use(BACKEND_PORT):
            print(f"❌ Backend port {BACKEND_PORT} is already in use.")
            print("👉 Try: python run.py --backend-port 8001")
            sys.exit(1)

        if check_port_in_use(FRONTEND_PORT):
            print(f"❌ Frontend port {FRONTEND_PORT} is already in use.")
            print("👉 Try: python run.py --frontend-port 7000")
            sys.exit(1)

        # Start servers
        backend_proc = start_backend()
        time.sleep(2)  # Give backend time to start
        frontend_proc = start_frontend()

        print(f"Backend API: {BACKEND_URL}")
        print(f"Docs: {BACKEND_URL}/docs")
        print(f"Frontend: {FRONTEND_URL}")
        print("Press Ctrl+C to stop.")

        while True:
            time.sleep(1)

            if backend_proc.poll() is not None:
                print("❌ Backend stopped.")
                break

            if frontend_proc.poll() is not None:
                print("❌ Frontend stopped.")
                break

    except KeyboardInterrupt:
        print("\nStopping servers...")

    finally:
        stop_process(frontend_proc)
        stop_process(backend_proc)
        print("All servers stopped.")