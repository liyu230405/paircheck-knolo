# What was tested

The fixture models a host that promises the Core guide's wording to an operator. The input texts are real. The rollout, host budget, template and anchor choices are authored examples selected after exploratory searches. This is a reproducible interaction witness, with no claim about frequency in production or a defect in Knolo ranking.

## Decision boundary

Continue only if live MCP shows a lost passage under a fixed host budget and a replayed fix that preserves the incoming material. Stop if the gain is only another synthetic optimizer score or a larger test suite. The eight-build experiment passed that threshold. The particularly useful finding was that all three isolated addition tests passed.

- A baseline-only or isolated-addition smoke test misses the regression. A full integration test detects it. Starting from the complete release and removing one guide at a time also identifies both contributors here. That cheaper method is a good first step. It cannot generally enumerate all minimal causes, especially with nonmonotonic ranking.
- For each protected template, collect the failing subsets and keep a set exactly when no strict subset failed. Evaluating the complete power set avoids assuming monotonicity. Runtime grows as 2^n builds, capped at 32. The implementation handles additions only. A release can pass even if some intermediate subsets fail.
- A larger return limit and a manual source qualifier both work here. The automatic candidate uses exactly that simple qualifier. The contribution is isolating the interaction and testing the edit at the actual host boundary. It does not outperform someone who already knows the appropriate qualifier. A narrow query may lose useful context and is only offered for reviewed templates.
- CLI verification also succeeds for the miss. Returned excerpt bytes exclude transport overhead and do not measure model tokens, latency or answer correctness. No model or user study was involved.

## Evidence chain

Linux, Node v24.24.0, npm 11.21.3, Python 3.12.16. npm package-lock.json provides tarball URLs, integrity fields and licenses. Each source uses the first N blank-line-delimited blocks after its README heading, with a new title and frontmatter.

| npm package | version | N |
|---|---|---|
| @knolo/core | 6.2.7 | 2 |
| @knolo/box | 0.1.2 | 2 |
| @knolo/cli | 6.2.11 | 3 |
| @knolo/mcp | 0.2.4 | 2 |
| @knolo/tools | 0.2.5 | 3 |

The independent Node fixture check reads installed upstream documentation, verifies image hashes, checks the eight subset outcomes from actual saved excerpt strings, and checks the reviewed edit. Python replay rebuilds from docs, remounts in isolated homes, compares the complete normalized trace, then verifies and cites the bundled receipts against their images. Receipts cover two protected queries on each of eight builds plus three incoming checks and one scoped retry. The larger-limit control is replayed live without a saved bundle. Empty hits in user cases have no hit receipt to export. Timestamps and receipt IDs can differ across new builds. Treat code, lock, source, policy and expected pins as trusted review inputs.

Eight Python tests cover broken baselines, changed spans, wrong receipts, input validation and other failure paths. adverse.py separately reproduced rejection of a falsified diagnosis and an altered receipt pack digest in temporary copies. No external human validation, Windows or macOS runs.

## Related work and scope

The [challenge](https://github.com/HiveForensics-AI/knolo-core/issues/294) judges combined contributions. [Recall Check](https://github.com/HiveForensics-AI/knolo-core/issues/294#issuecomment-7665231677) already checks passages and tunes limits. [knolo eval proposal](https://github.com/HiveForensics-AI/knolo-core/pull/3757) evaluates retrieval against sources. [Term coverage](https://github.com/HiveForensics-AI/knolo-core/pull/4688) addresses verified excerpts. These are related approaches, not dependencies. PairCheck asks which combinations alone suffice to break the host contract, with rebuilds and receipts for the controls.

A new adapter was deprioritized given overlapping host work including [Flowise](https://github.com/HiveForensics-AI/knolo-core/pull/4168) and [Aider](https://github.com/HiveForensics-AI/knolo-core/pull/563). No specific unresolved core defect was established during this review. This is a standalone private Lane 3 candidate, with no upstream changes or implied contest placement.
