---
name: mcp
description: Knolo mcp package notes.
---
# Knolo mcp
`@knolo/mcp` is how an agent consumes knowledge another agent shared. It is
a read-only [MCP](https://modelcontextprotocol.io) server for a pinned Knolo
V5 Knowledge Image. It exposes `knolo_search`, `knolo_get`, `knolo_verify`,
and `knolo_status`, the same four tools as `@knolo/openclaw`. Pins, policy
checks, and query receipts come from `@knolo/tools`. When at least one mount
includes a `kar` block, the server also exposes `knolo_kar_evaluate`,
`knolo_kar_verify`, and `knolo_cortex_verify`. A mount with an empty `kite`
block also exposes `knolo_kite_evaluate` and `knolo_kite_verify`.

The server speaks stdio only. It does not download images, open a runtime
network connection, write or compile knowledge, or expose MCP resources or
prompts. Install and pin each image before starting it. A hash, state-root,
or policy-root mismatch exits non-zero before the MCP connection starts.
Optional mount fields `builtAt`, `sourceDigest`, and `sourceRoots`, plus
`grokHome`, let `knolo_status` and `knolo_verify` report a stale source tree.
Without those fields the status object stays `imageId`, `stateRoot`, `source`,
and `status`. A stale source does not make a matching pin invalid.
