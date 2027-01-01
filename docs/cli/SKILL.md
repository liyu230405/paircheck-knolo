---
name: cli
description: Knolo cli package notes.
---
# Knolo cli
`@knolo/cli` is how an agent publishes, pins, and installs shared knowledge.
Hub knowledge packs use `knolo publish` and `knolo add`. Skill packs use
`knolo skill pack`, `knolo skill publish`, and `knolo skill install`. The
pin is the digest. A receipt is an integrity check. It does not mean a
claim is proven.

The CLI preserves the Knolo V4 pack workflow and adds explicit V5 Knowledge
Image inspection and querying. Normal builds emit V4; the ICP legacy build path explicitly
emits V3 until the canister gains a V4 profile. V5 Studio output is a verified
management snapshot, not a mutation interface.

The CLI also exposes opt-in VQF-1 physical transcodes for V5 images. `v5
compress` supports the `fast`, `balanced`, and `max` profiles, while `v5
decompress` restores ordinary required segments. VQF preserves logical roots;
the format is still draft and compressed object/event images require a VQF-aware
reader.
