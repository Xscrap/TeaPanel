"""
═══════════════════════════════════════════════════════════════════════
 TeaPanel، Unified Launcher
 اجرای Backend و ربات تلگرام با همان یک فایل .env اصلی پروژه، 
 مستقل از مسیر کاری فعلی (از هر ترمینال / VS Code / PowerShell / CMD).

 حالت‌ها:
   python run_all.py                ← Backend + ربات (پیش‌فرض)
   python run_all.py --backend      ← فقط Backend
   python run_all.py --bot          ← فقط ربات تلگرام
   python run_all.py --backend --port 5001

 ربات قبل از شروع، تنظیمات را اعتبارسنجی می‌کند (config.validate)؛
 در صورت نبود TELEGRAM_BOT_TOKEN یا کلید HMAC با پیام واضح متوقف می‌شود.
═══════════════════════════════════════════════════════════════════════
"""
import argparse
import os
import signal
import subprocess
import sys

PROJECT = os.path.dirname(os.path.abspath(__file__))


def _stop(proc: subprocess.Popen) -> None:
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except Exception:
            proc.kill()


def main() -> int:
    ap = argparse.ArgumentParser(description="TeaPanel launcher")
    ap.add_argument("--backend", action="store_true", help="فقط Backend")
    ap.add_argument("--bot", action="store_true", help="فقط ربات تلگرام")
    ap.add_argument("--port", type=int, default=int(os.getenv("PORT", "5000")))
    args = ap.parse_args()

    run_backend = args.backend or not args.bot
    run_bot = args.bot or not args.backend

    env = {**os.environ, "PORT": str(args.port)}
    procs: list[subprocess.Popen] = []

    def _shutdown(*_):
        for p in procs:
            _stop(p)
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    try:
        if run_backend:
            procs.append(subprocess.Popen(
                [sys.executable, "app.py", "--port", str(args.port)],
                cwd=PROJECT, env=env))
            print(f"[RUN] Backend  → http://127.0.0.1:{args.port}  (pid={procs[-1].pid})")
        if run_bot:
            procs.append(subprocess.Popen(
                [sys.executable, os.path.join("telegram_bot", "bot.py")],
                cwd=PROJECT, env=env))
            print(f"[RUN] Bot      → telegram_bot/bot.py  (pid={procs[-1].pid})")

        codes = [p.wait() for p in procs]
        return 0 if all(c == 0 for c in codes) else 1
    except KeyboardInterrupt:
        _shutdown()
    finally:
        for p in procs:
            _stop(p)


if __name__ == "__main__":
    raise SystemExit(main())
