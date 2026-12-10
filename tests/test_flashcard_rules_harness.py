"""Missed cards, dodges and enemy attacks, driven through the real game loop."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_flashcard_rules_in_the_headless_game():
    result = subprocess.run(
        [sys.executable, str(ROOT / "harness" / "checks" / "probe_flashcard_rules.py")],
        capture_output=True, text=True, timeout=180,
    )
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-3000:]
