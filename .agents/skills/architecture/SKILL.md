---
name: architecture
description: Evaluate a product boundary, design change, compatibility risk or ADR before changing implementation.
---

# Design against the contract

Read the assigned issue, the accepted Builder contract and the [product boundary](../../../docs/engineering.md#product-boundary). Builder papers and ADRs must be approved before they govern runtime work; they are not supplied by this bootstrap. Check the revision and decision status. A pending draft and an experiment are not approval.

From the root use `git grep -n 'ownership'` and `git ls-files`. Map the writer, reader, enforcement point, deletion path and failure recovery for each changed object. Core owns Projects and commercial authorization. The Operator reconciles authorized Kubernetes state. Builder produces an image and hands deployment to the Operator. Prefer established build and isolation primitives over speculative services. Keep user configuration separate from protected operations.

Trace one ordinary case, one failed update and one interruption. Check old inputs, upgrades, rollback limitations and retained data. If a requirement conflicts, identify the exact pending owner choice. For authorized contract changes update the canonical section, rationale, examples and tests together. Use `python3 scripts/check-docs.py` and `git diff --check`. Return the decision status, affected paths, compatibility impact and evidence still needed.

For unfamiliar packages, use Gopls package APIs and symbol references. A [local code map](../go-development/SKILL.md#local-code-map) can help trace cross-package dependencies. Inspect only approved source and confirm inferred relationships in Go code. Do not refresh unrelated graphs.
