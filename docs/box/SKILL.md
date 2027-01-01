---
name: box
description: Knolo box package notes.
---
# Knolo box
`@knolo/box` turns a host agent's local skills into a pinned V5 Knowledge
Image and starts the existing read-only `knolo-mcp` server as one process.
It is a builder and a launcher. It does not proxy JSON-RPC, and it does not
call a model.

npm `latest` is `@knolo/box@0.1.2` and includes `export`. `@knolo/box@0.1.1` includes `ensure-fresh` and has no `export` command. From this repository, after the workspace build:
