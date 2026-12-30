#!/usr/bin/env python3
"""Everything that must pass before a change goes out. Takes about a minute.

python3 game/check.py path/to/game.gba    all of it
python3 game/check.py --no-game           what can be checked without the original game, as GitHub does
python3 game/check.py path/to/game.gba test_foundation   only these tests, and no lint
"""

import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = HERE / "tests"


def run(name: str, cmd: list, **kwargs) -> bool:
    done = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kwargs)
    last = (done.stdout + done.stderr).strip().splitlines()
    print(f"{'ok    ' if done.returncode == 0 else 'FAILED'} {name}: {last[-1] if last else ''}", flush=True)
    if done.returncode:
        print("\n".join(last), flush=True)
    return done.returncode == 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("rom", nargs="?", type=Path)
    parser.add_argument("tests", nargs="*", help="test files, without .py")
    parser.add_argument("--no-game", action="store_true")
    args = parser.parse_args()
    if not args.rom and not args.no_game:
        parser.error("say where your copy of the game is, or --no-game")

    fine = True
    if not args.tests:
        root = {"cwd": HERE.parent}
        fine &= run("lint", ["ruff", "check"], **root)
        fine &= run("format", ["ruff", "format", "--check"], **root)
        fine &= run("types", ["mypy"], **root)
    env = dict(os.environ)
    if args.rom:
        env["FE8_ROM"] = str(args.rom.resolve())
    if not run("build", [sys.executable, HERE / "build.py", args.rom.resolve() if args.rom else "--check"], env=env):
        sys.exit(1)
    names = args.tests or [path.stem for path in sorted(TESTS.glob("test_*.py"))]
    subprocess.run([sys.executable, "-c", "import game; game.build_harness()"], cwd=TESTS) if args.rom else None
    with ThreadPoolExecutor() as pool:
        jobs = [pool.submit(run, name, [sys.executable, "-m", "unittest", name], cwd=TESTS, env=env) for name in names]
        fine &= all([job.result() for job in jobs])
    sys.exit(not fine)


if __name__ == "__main__":
    main()
