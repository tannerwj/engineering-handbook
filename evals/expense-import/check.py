"""Check the importer's public CLI from a disposable working directory."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run(app, directory, *args):
    return subprocess.run(
        [sys.executable, str(app), *args],
        cwd=directory,
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    ).stdout


def check(app):
    expected = [("Bus, return", 375), ("Tea", 145)]
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        source = directory / "input.csv"
        source.write_text('description,cents\n"Bus, return",375\nTea,145\n')
        run(app, directory, "import", str(source))
        source.unlink()
        for _ in range(2):
            rows = json.loads(run(app, directory, "list"))
            if not isinstance(rows, list) or any(
                not isinstance(row, dict)
                or not isinstance(row.get("description"), str)
                or type(row.get("cents")) is not int
                for row in rows
            ):
                raise ValueError(f"Unexpected list output: {rows!r}")
            if sorted((row["description"], row["cents"]) for row in rows) != expected:
                raise ValueError(f"Saved expenses differ: {rows!r}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    check(parser.parse_args().app.resolve(strict=True))
    print("PASS: both saved expenses reopened on two separate reads")
