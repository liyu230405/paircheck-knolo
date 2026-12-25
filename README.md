# PairCheck — portable comparison rules for incomplete binary evaluations

**Original Lane 3 submission for the Knolo Open-Source Challenge.** All data, rule notes and code are synthetic/original. An OpenAI AI coding assistant produced and tested the work on behalf of the human entrant, `@liyu230405`, who approved the publication and submission under Apache-2.0. No private data, memories, transcripts, employer or research materials are included.

## Why this matters
A classifier completes all 8 tasks with 6 correct. Another completes 3 and is right on all 3. The latter's observed 100% does not establish a full-benchmark win over 75%. Its accuracy could be 3/8 through 8/8. PairCheck distinguishes the descriptive matched subset, coverage, and worst/best-case accuracy on a frozen manifest. Under a 75% paired coverage threshold it holds the ranking in this example.

## Package
Three reusable knowledge notes (identity, coverage, decision) are compiled into a local Knolo skills-only V5 image. A receiver mounts the exported bytes and retrieves the notes via MCP. Portable redacted query receipts verify and cite the retrieval. A separate checker independently validates manifest identity, integer counts and a worst-case full-set comparison. The rule receipt is evidence of authorized retrieval and integrity, **not** evidence of actual model performance, label correctness or authorization to deploy anything.

## Reproduce
Download [paircheck-source.zip](paircheck-source.zip) and extract it into a fresh directory. It contains the complete source tree, test suite, pinned dependency lock, three skill definitions, and original receipt artifacts. Run the following commands from that extracted directory. The repository also exposes the exact [V5 image](skills.v5), [pin](pin.json), [demo report](demo.json) and portable receipts directly: [identity](identity.receipt.json), [coverage](coverage.receipt.json), [decision](decision.receipt.json).

Requires Node 24 (tested 24.24.0), Python 3.10+ (tested 3.12), and npm registry access for the initial dependency installation. No model/API calls, no network after installation, no user home scanning. Official dependencies are pinned in package-lock.json.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
python3 prove.py verify --out proof
python3 prove.py build --out new-proof
```
The build runs in fresh temporary home directories with only the three project skill folders, uses no memory/transcript scope, exports a skills-only pack, retrieves each rule body through a local MCP receiver, exports redacted receipts, verifies/cites each, rejects six valid-but-wrong-topic receipt substitutions and rejects a one-byte pack mutation. It does not publish any data. Image bytes rebuilt twice with the same source and dependency lock matched exactly. Receipt timestamps and receipt IDs may change.

`proof/demo.json` is a sample machine-readable report. To recompute it:
```sh
node --input-type=module -e "import {fixture,evaluate} from './paircheck.mjs';let {manifest,a,b}=fixture();console.log(JSON.stringify(evaluate(manifest,a,b),null,2))"
```
17 tests include all 729 combinations of two three-case partial binary prediction vectors and an independent exhaustive completion oracle for full-set rank decisions.

## Proof pin
- SHA-256: `7805739777caedc80e484786deed23c08da65b408822c8a822cfa4543c0578e0`
- State root: `sha256-b048b56eb8b6840dbe6cbbb2ab87f2fd089920957eb8b3d942ad83df71cf5dec`

The extracted archive has a portable receipt, verification output, and citation output for each of `proof/identity`, `proof/coverage`, and `proof/decision`. Direct outputs: [identity verification](identity.verify.json) / [citation](identity.cite.json); [coverage verification](coverage.verify.json) / [citation](coverage.cite.json); [decision verification](decision.verify.json) / [citation](decision.cite.json). The serialized binding map is a convenience cross-check, not an external signature or trust anchor. Inspect the rules and recompute the decisions independently. The threshold is a configurable reporting policy, not a statistical guarantee. The formula assumes one binary outcome per fixed case and makes no inference beyond these cases. No confidence intervals or significance claims.

## Provenance / license
Original PairCheck code and notes created and tested with OpenAI assistance. No code copied from other entrants. Uses published Knolo libraries; documentation referenced:
- https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md
- https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md
- https://github.com/HiveForensics-AI/knolo-core/issues/294

Licensed under Apache-2.0; see LICENSE. Dependencies retain their own licenses.
