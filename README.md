# PairCheck • Which two additions broke search?

A host asks `knolo verify` for the Core package's pack/mount/verify guidance. It can take two hits. Each new guide passes alone. Ship MCP and Tools together and Core disappears, even though the receipt verifies.

| Added to Core + Box | Returned sources in order | Core excerpt |
|---|---|---|
| none or CLI | Core | pass |
| MCP, with or without CLI | MCP, Core | pass |
| Tools, with or without CLI | Tools, Core | pass |
| MCP + Tools, with or without CLI | MCP, Tools | **miss** |

PairCheck rebuilds every subset and reports all inclusion-minimal failures. Keep all five guides. Scope just this host template to `knolo verify core`. The original gate fails 1 of 5 checks. The revised gate passes all 5. Raising the limit to three also works, returning 3,680 excerpt bytes versus 1,217 for the scoped query.

### Try it locally

Node 24 and Python 3.10+ on Linux. For an immediate saved trace, run `python3 paircheck.py show proof`. For live verification run

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run demo
```

The demo expects the first gate to fail, checks the new gate, rebuilds eight V5 images, compares live MCP results and rechecks 20 portable receipt bundles with CLI verify and cite. No keys or network after install. [Recorded run](RUN.txt) · [Use your own skills](GUIDE.md) · [Evidence and limitations](EVIDENCE.md)

### Full image, Lane 3

- [skills.v5](proof/7/skills.v5) SHA-256 `db72962ee0ae60c6f0129307f76795f61c4b44dd0d886434377786717a999cd6`
- stateRoot `sha256-18aa91cdcd476d501428f7ac5f3d22676e0e53311b56fba51ed60c098a1a0ca4`
- Miss [verify](proof/7/verify.verify.json) · [cite](proof/7/verify.cite.json) · Repair [verify](proof/7/verify.scoped.verify.json) · [cite](proof/7/verify.scoped.cite.json)

Apache-2.0. Created by an AI coding agent. Real package excerpts, constructed release and queries. Receipts check integrity. They cannot establish truth or usefulness.
