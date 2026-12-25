#!/usr/bin/env python3
"""Dependency-free release preflight for TeaPanel.

This is a local guardrail, not a replacement for Gitleaks. The GitHub workflow
runs Gitleaks against the complete Git history as well as this working tree.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_SUFFIXES = {".woff", ".woff2", ".ttf", ".otf", ".png", ".jpg", ".jpeg", ".gif", ".ico"}
ALLOW_MARKERS = ("EXAMPLE_DO_NOT_USE", "TEST_TOKEN_PLACEHOLDER", "<BOT_TOKEN_FROM_BOTFATHER>")

PATTERNS = {
    "Telegram bot token": re.compile(r"\b\d{5,15}:[A-Za-z0-9_-]{30,}\b"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    "Slack token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "Private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}

def main() -> int:
    errors: list[str] = []
    if (ROOT / ".env").exists():
        errors.append(".env exists in the release tree")
    forbidden_names = {"master.key", "id_rsa", "id_ed25519"}
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if ".git" in rel.parts or "__pycache__" in rel.parts:
            continue
        if path.name.lower() in forbidden_names:
            errors.append(f"forbidden secret/key file: {rel.as_posix()}")
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        except OSError as exc:
            errors.append(f"cannot read {rel.as_posix()}: {exc}")
            continue
        for label, pattern in PATTERNS.items():
            for match in pattern.finditer(content):
                token = match.group(0)
                if any(marker in token for marker in ALLOW_MARKERS):
                    continue
                line = content.count("\n", 0, match.start()) + 1
                errors.append(f"{label} pattern in {rel.as_posix()}:{line}")
    data_dir = ROOT / "data"
    if data_dir.exists():
        unexpected = [p for p in data_dir.rglob("*") if p.is_file() and p.name != ".gitkeep"]
        if unexpected:
            errors.extend(f"runtime data must not ship: {p.relative_to(ROOT).as_posix()}" for p in unexpected)
    if errors:
        print("TeaPanel release preflight: FAILED")
        print("\n".join(f"- {item}" for item in errors))
        return 1
    print("TeaPanel release preflight: PASS (working tree scanned; Gitleaks handles Git history in CI)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
