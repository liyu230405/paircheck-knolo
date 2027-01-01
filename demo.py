"""Run the actual host gate twice, then rebuild and audit every subset."""

import subprocess, sys
from knolo import ROOT

pin = "db72962ee0ae60c6f0129307f76795f61c4b44dd0d886434377786717a999cd6"


def run(*args, expected=0):
    code = subprocess.run(args, cwd=ROOT).returncode
    if code != expected:
        raise SystemExit(f"Expected exit {expected}, received {code}")


if __name__ == "__main__":
    run("node", "oracle.mjs")
    for name, code in [("contract.json", 1), ("reviewed.json", 0)]:
        print(name, flush=True)
        run(
            sys.executable,
            "paircheck.py",
            "gate",
            "proof/7",
            "--sha256",
            pin,
            "--contract",
            name,
            expected=code,
        )
    run(sys.executable, "paircheck.py", "replay", "proof")
