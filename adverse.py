"""Negative integration checks in disposable copies only."""

from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import CalledProcessError
from knolo import ROOT, read, write
from paircheck import replay, audit
import shutil


def expect_failure(fn, kind, reason):
    try:
        fn()
    except kind as exc:
        if reason not in str(exc):
            raise
        print("Rejected", reason)
        return
    raise AssertionError("unexpected acceptance")


if __name__ == "__main__":
    with TemporaryDirectory() as td:
        out = Path(td) / "copy"
        shutil.copytree(ROOT / "proof", out)
        p = out / "report.json"
        report = read(p)
        report["decision"]["minimalFailures"]["verify"] = [["cli"]]
        write(p, report)
        expect_failure(
            lambda: replay(ROOT / "contract.json", out), ValueError, "fresh builds"
        )
        folder = out / "7"
        q = folder / "verify.receipt.json"
        data = read(q)
        data["pack"]["byteSha256"] = "0" * 64
        write(q, data)
        expect_failure(
            lambda: audit(folder, report["runs"][7]), CalledProcessError, "verify"
        )
