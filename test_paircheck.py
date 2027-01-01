import unittest
from copy import deepcopy
from paircheck import (
    ROOT,
    validate,
    read,
    diagnose,
    frontier,
    bind,
    observe,
    request,
    gate,
)


class TestRelease(unittest.TestCase):
    def setUp(self):
        self.c = read(ROOT / "contract.json")
        self.runs = read(ROOT / "proof/report.json")["runs"]

    def test_nonmonotonic(self):
        # Failure can disappear when more documents are added.
        self.assertEqual(
            frontier([["a", "b", "c"], ["a", "b"], ["c"]]), [["a", "b"], ["c"]]
        )
        self.runs[7]["queries"]["verify"]["ok"] = True
        self.assertEqual(
            diagnose(self.c, self.runs)["minimalFailures"]["verify"], [["mcp", "tools"]]
        )

    def test_bad_baseline(self):
        self.runs[0]["queries"]["verify"]["ok"] = False
        with self.assertRaises(ValueError):
            diagnose(self.c, self.runs)

    def test_no_partial_fix(self):
        for key in ("verify.scoped", "transport"):
            r = deepcopy(self.runs)
            r[-1]["queries"][key]["ok"] = False
            d = diagnose(self.c, r)
            self.assertEqual((d["status"], d["patch"]), ("HOLD", {}))

    def test_swapped_receipt(self):
        obs = self.runs[7]["queries"]["verify"]
        with self.assertRaises(ValueError):
            bind(read(ROOT / "proof/7/verify.scoped.receipt.json"), obs)

    def test_wrong_span(self):
        obs = self.runs[7]["queries"]["verify"]
        obs["hits"][0]["end"] -= 1
        with self.assertRaises(ValueError):
            bind(read(ROOT / "proof/7/verify.receipt.json"), obs)

    def test_isolated_evidence(self):
        row = self.c["protect"][0]
        h = self.runs[0]["queries"]["verify"]["hits"][0].copy()
        h.update(imageId="skills", stateRoot="root", receiptId="id")

        def run(hits):
            return observe(lambda *_: dict(hits=hits), request(row, 2), row, "root")[0][
                "ok"
            ]

        self.assertTrue(run([h]))
        self.assertFalse(run([]))
        self.assertFalse(
            run(
                [
                    {**h, "excerpt": h["excerpt"].replace("/core/", "/fake/")},
                    {**h, "excerpt": h["excerpt"][:80]},
                ]
            )
        )
        with self.assertRaises(ValueError):
            run([{**h, "stateRoot": "other"}])

    def test_invalid_inputs(self):
        for update in [
            dict(limit=True),
            dict(add=["../escape"]),
            dict(add=["core"]),
            dict(require=self.c["protect"]),
            dict(add=["a"] * 6),
        ]:
            with self.assertRaises(ValueError):
                validate({**self.c, **update}, ROOT / "docs")

    def test_wrong_pin(self):
        with self.assertRaises(ValueError):
            gate(ROOT / "contract.json", ROOT / "proof/7", "0" * 64)
