---
name: core
description: Knolo core package notes.
---
# Knolo core
Agents use `@knolo/core` to pack, mount, and verify knowledge they share.
The image is a portable file. The pin is its digest. A receipt is an
integrity check. It does not mean a claim is proven.

**Package `6.2.7`.** The Version 4 contract remains the pack surface: v4
packs, analyzer profiles, deterministic retrieval plans, verifiable receipts,
evidence spans, and TrustBench conformance. `6.2.1` adds optional `textQuery`
plans. A plan with `textQuery` matches whole words. An EQL `SEARCH` plan
without `textQuery` still requires every term as a substring, in object id
order. `6.2.2` adds the direct exchange and capsule helpers used by
`@knolo/exchange`. `6.2.3` adds the optional `@knolo/core/kite` entry. The
root entry does not load it. `6.2.4` publishes `checkKnowledgePublishV5` and
`verifyKnoloReceiptBundleV1`. `6.2.5` caps V5 CBOR array and map nesting at
32 in the TypeScript reader. `6.2.6` stamps the lease recovery, CBOR bigint bounds, KITE date and certificate checks, merge view keys, analyzer profile checks, and the file URL mount. `6.2.7` stamps the `data:` mount block and the encoded NUL file URL reject. npm `latest` is `6.2.7`.
