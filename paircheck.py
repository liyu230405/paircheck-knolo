"""Counterfactual pack builds for fixed host queries."""

import argparse, itertools, re, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from knolo import ROOT, build, receiver, command, result, read, write, sha


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def validate(c, docs):
    b, a = c["base"], c["add"]
    check(
        type(b) == type(a) == list and b and 1 <= len(a) <= 5,
        "need base and 1..5 additions",
    )
    check(type(c["limit"]) == int and 1 <= c["limit"] <= 9, "limit 1..9")
    names = b + a
    check(
        all(
            isinstance(x, str) and re.fullmatch("[a-z][a-z0-9-]{0,40}", x)
            for x in names
        )
        and len(set(names)) == len(names),
        "invalid or duplicate skill",
    )
    for x in names:
        p = docs / x / "SKILL.md"
        check(
            p.is_file() and not p.is_symlink() and not p.parent.is_symlink(),
            "expected regular SKILL.md",
        )
    ids = set()
    check(c["protect"] and isinstance(c["require"], list), "need protected queries")
    for group, sources in [("protect", b), ("require", names)]:
        for row in c[group]:
            check(
                type(row) == list
                and len(row) == 4
                and all(isinstance(z, str) and z.strip() for z in row),
                "bad contract row",
            )
            key, q, src, needle = row
            check(
                re.fullmatch("[a-z][a-z0-9-]{0,40}", key)
                and key not in ids
                and src in sources,
                "invalid contract key or source",
            )
            check(
                needle
                in (docs / src / "SKILL.md")
                .read_text(encoding="utf8")
                .split("\n---\n", 1)[-1],
                "missing anchor",
            )
            ids.add(key)


def subsets(a):
    return [s for n in range(len(a) + 1) for s in itertools.combinations(a, n)]


def request(row, k):
    return dict(query=row[1], limit=k, imageIds=["skills"])


def observe(call, req, row, root):
    hits = call("knolo_search", req)["hits"]
    check(len(hits) <= req["limit"], "unexpected result count")
    found = False
    evidence = []
    for h in hits:
        check(h["stateRoot"] == root and h["imageId"] == "skills", "unexpected mount")
        path, _, body = h["excerpt"].partition("\n\n")
        src = path.split("\n")[0]
        found |= src == "source: skills/" + row[2] + "/SKILL.md" and row[3] in body
        evidence.append(
            {
                k: h[k]
                for k in (
                    "objectId",
                    "excerpt",
                    "start",
                    "end",
                    "match",
                    "planRoot",
                    "resultRoot",
                )
            }
        )
    return dict(request=req, ok=found, hits=evidence), (
        hits[0]["receiptId"] if hits else None
    )


def save(home, config, out, tag, rid):
    p = out / (tag + ".receipt.json")
    command(
        home,
        "knolo",
        "receipt",
        "export",
        rid,
        "--config",
        config,
        "--out",
        p,
        "--redact",
    )
    for verb in ["verify", "cite"]:
        write(
            out / (tag + "." + verb + ".json"),
            result(home, "knolo", "receipt", verb, p, "--pack", out / "skills.v5"),
        )


def trial(c, docs, out, changes, export):
    out.mkdir()
    full = len(changes) == len(c["add"])
    with tempfile.TemporaryDirectory() as td:
        home = Path(td)
        src = home / "input"
        for name in c["base"] + list(changes):
            (src / name).mkdir(parents=True)
            shutil.copyfile(docs / name / "SKILL.md", src / name / "SKILL.md")
        build(out, src)
        queries = {}
        k = c["limit"]
        with receiver(home, out) as (call, config, root):

            def run(tag, row, limit, record=False):
                obs, rid = observe(call, request(row, limit), row, root)
                queries[tag] = obs
                if export and record and rid:
                    save(home, config, out, tag, rid)
                return obs["ok"]

            for row in c["protect"]:
                key, q, name, _ = row
                ok = run(key, row, k, True)
                if full and not ok:
                    run(key + ".wide", row, k + 1)
                    run(key + ".scoped", [key, q + " " + name, *row[2:]], k, True)
            if full:
                for row in c["require"]:
                    run(row[0], row, k, True)
        return dict(add=list(changes), pin=read(out / "pin.json"), queries=queries)


def frontier(bad):
    return [list(x) for x in bad if not any(set(y) < set(x) for y in bad)]


def diagnose(c, runs):
    base, full = runs[0], runs[-1]
    causes = {}
    patch = {}
    missing = []
    for key, *_ in c["protect"]:
        check(base["queries"][key]["ok"], "broken baseline: " + key)
        bad = [r["add"] for r in runs if not r["queries"][key]["ok"]]
        causes[key] = frontier(bad)
        if not full["queries"][key]["ok"]:
            scoped = full["queries"][key + ".scoped"]
            if scoped["ok"]:
                patch[key] = scoped["request"]
            else:
                missing.append(key)
    for key, *_ in c["require"]:
        if not full["queries"][key]["ok"]:
            missing.append(key)
    return dict(
        minimalFailures=causes,
        unresolved=missing,
        status="HOLD" if missing else "REVIEW_PATCH" if patch else "PASS",
        patch={} if missing else patch,
    )


def matrix(path, out, export):
    c = read(path)
    docs = path.parent / "docs"
    validate(c, docs)
    out.mkdir()

    def work(pair):
        i, s = pair
        return trial(c, docs, out / str(i), s, export)

    with ThreadPoolExecutor(2) as pool:
        runs = list(pool.map(work, enumerate(subsets(c["add"]))))
    report = dict(
        contract=sha(path),
        sources={x: sha(docs / x / "SKILL.md") for x in c["base"] + c["add"]},
        runs=runs,
        decision=diagnose(c, runs),
    )
    write(out / "report.json", report)
    return report


def bind(bundle, obs):
    r = bundle["receipt"]
    req = obs["request"]
    qr = r["queryResult"]
    check(
        r["imageId"] == "skills"
        and r["query"] == req["query"]
        and qr["plan"]["limit"] == req["limit"],
        "receipt request mismatch",
    )
    check(
        r["returned"]
        == [{k: h[k] for k in ("objectId", "start", "end")} for h in obs["hits"]],
        "receipt hit mismatch",
    )
    for h in obs["hits"]:
        check(
            all(h[k] == qr[k] for k in ("planRoot", "resultRoot"))
            and h["match"] == r["match"],
            "different query result",
        )


def audit(folder, run):
    with tempfile.TemporaryDirectory() as td:
        home = Path(td)
        pack = folder / "skills.v5"
        check(
            sha(pack) == run["pin"]["sha256"]
            and read(folder / "pin.json") == run["pin"],
            "pack mismatch",
        )
        for tag, obs in run["queries"].items():
            if tag.endswith(".wide") or not obs["hits"]:
                continue
            p = folder / (tag + ".receipt.json")
            bundle = read(p)
            bind(bundle, obs)
            for verb in ["verify", "cite"]:
                actual = result(home, "knolo", "receipt", verb, p, "--pack", pack)
                check(
                    actual == read(folder / (tag + "." + verb + ".json")),
                    "changed " + verb,
                )
                if verb == "verify":
                    check(
                        actual["ok"]
                        and actual["redactedCaller"]
                        and actual["decision"] == "allow"
                        and actual["integrity"] == "record-and-replay",
                        "invalid receipt",
                    )


def replay(path, out):
    saved = read(out / "report.json")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "fresh"
        fresh = matrix(path, tmp, False)
        check(saved == fresh, "fresh builds or MCP responses disagree with report")
        for i in range(len(fresh["runs"])):
            check(
                read(tmp / str(i) / "policy.json")
                == read(out / str(i) / "policy.json"),
                "policy mismatch",
            )
    with ThreadPoolExecutor(2) as pool:
        list(
            pool.map(
                lambda pair: audit(out / str(pair[0]), pair[1]),
                enumerate(fresh["runs"]),
            )
        )
    return fresh


def show(report):
    for i, r in enumerate(report["runs"]):
        print(f"{i} +{','.join(r['add']) or '(baseline)'}")
        for key, obs in r["queries"].items():
            paths = [
                h["excerpt"]
                .splitlines()[0]
                .removeprefix("source: skills/")
                .removesuffix("/SKILL.md")
                for h in obs["hits"]
            ]
            size = sum(len(h["excerpt"].encode()) for h in obs["hits"])
            print("  ", key, "OK" if obs["ok"] else "MISS", paths, size, "bytes")
    print(report["decision"])


def gate(path, folder, pin):
    c = read(path)
    validate(c, path.parent / "docs")
    check(sha(folder / "skills.v5") == pin, "untrusted image")
    ok = True
    with tempfile.TemporaryDirectory() as td:
        home = Path(td)
        with receiver(home, folder) as (call, _, root):
            for row in c["protect"] + c["require"]:
                obs, _ = observe(call, request(row, c["limit"]), row, root)
                print("PASS" if obs["ok"] else "MISS", row[0], row[1])
                ok &= obs["ok"]
    return 0 if ok else 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["build", "replay", "show", "gate"])
    p.add_argument("folder", type=Path)
    p.add_argument("--contract", type=Path, default=ROOT / "contract.json")
    p.add_argument("--sha256")
    args = p.parse_args()
    folder = args.folder.resolve()
    if args.mode == "gate":
        return gate(args.contract, folder, args.sha256)
    if args.mode == "show":
        print("Saved observations only. Run replay to verify.")
        report = read(folder / "report.json")
    elif args.mode == "build":
        report = matrix(args.contract, folder, True)
    else:
        report = replay(args.contract, folder)
        print("Fresh matrix matched and portable receipts verified and cited.")
    show(report)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        import sys

        print("ERROR", type(error).__name__, str(error), file=sys.stderr)
        raise SystemExit(2)
