# Host workflow

Run commands from the extracted directory after npm ci. Use trusted local inputs. No global Knolo configuration is required.

### Gate an actual image

```sh
pin=db72962ee0ae60c6f0129307f76795f61c4b44dd0d886434377786717a999cd6
python3 paircheck.py gate proof/7 --sha256 "$pin"
# Expected exit 1. Review the single edit in reviewed.json before trying it.
python3 paircheck.py gate proof/7 --sha256 "$pin" --contract reviewed.json
# Expected exit 0.
```

Gate starts an isolated local mount and issues actual knolo_search requests. Use the same image ID (skills), query string and limit in your host. Exit 0 means every required source and literal anchor appeared together inside a returned excerpt. Exit 1 means a miss. Exit 2 indicates an error. Trust the contract, policy and pin independently before making a release decision. Gate checks behavior on the given image. Replay additionally rebuilds it from source.

### Diagnose your own release

1. Copy contract.json and docs/ to a separate directory. Choose one public, Apache-2.0-compatible SKILL.md per docs/name/ with standard Knolo Box frontmatter. Only these files are copied. The exporter is configured for Apache-2.0. Never include secrets or private content. Query text, excerpts and paths remain visible in local output even with caller redaction.
2. List unchanged skills in base and one to five proposed new skills in add. Use distinct lowercase ASCII names starting with a letter and up to 40 more letters, digits or hyphens. Freeze limit (1–9), protect and require before inspecting results. Rows are [unique name, host query, skill name, exact text]. Protect describes old promises. Require checks additional promises only on the complete release. Choose a specific passage in body text, respecting whitespace and line breaks.
3. Run the following with a new output directory.

```sh
python3 paircheck.py build local-run --contract /path/to/contract.json
python3 paircheck.py replay local-run --contract /path/to/contract.json
```

The numbered folders are ordered by subset size then input order. The last holds the full release. Read report.json for exact requests, excerpts, pins and decision.patch. A failed baseline aborts diagnosis. PASS applies to the full release only. HOLD means a required check still fails. REVIEW_PATCH means appending the skill name worked for each broken protected template. Review the new wording and repeat gate using the revised contract and trusted full pin. No queries are modified automatically. Build and replay return success for a completed experiment even if a regression was observed. Use gate in CI.

### Inspect one bundle directly

```sh
node_modules/.bin/knolo receipt verify proof/7/verify.receipt.json --pack proof/7/skills.v5
node_modules/.bin/knolo receipt cite proof/7/verify.receipt.json --pack proof/7/skills.v5
npm test
python3 adverse.py
```

npm run demo and oracle.mjs are specific to the supplied case. The general entry point is paircheck.py. Keep the original ZIP or trusted external digest for comparison.
