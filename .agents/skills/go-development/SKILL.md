---
name: go-development
description: Change or review Go code, dependencies or generated artifacts in an authorized Builder module.
---

# Work inside the actual Go module

Discover tracked modules with `git ls-files 'go.mod' '**/go.mod'`. Read the selected module's go.mod, local build targets and [developer tool inventory](../../../docs/engineering.md#developer-tools). Use the approved toolchain for that module and actual package paths from `go list ./...`. This bootstrap has no runtime Go module. Do not create one, choose the runtime language or claim Go behavior without an authorized implementation task.

Keep pure conversions deterministic. Pass context into blocking operations, propagate cancellation, release resources on every path and bound goroutine lifetimes. Wrap errors with operation context and preserve causes. Never include sensitive values. Use concrete types until a caller needs a small interface. Reuse established libraries appropriate to the accepted Builder contract.

Format changed Go files with gofmt. Run focused regression tests in the affected package and `go vet ./...`. For concurrency run a focused `go test -race` on the affected package where supported. Check `go mod tidy -diff` and `go mod verify` after dependency changes. Use the actual approved generation target for schema edits and inspect the diff. Return the module changes, tests, actual results and known gaps.

## Inspect Go code

For unfamiliar APIs use the [Gopls setup](../setup-tooling/SKILL.md). Start with go_workspace, then use go_search, go_file_context and go_package_api for declarations, type signatures and dependencies. Use go_symbol_references before changes and go_diagnostics afterwards. Check interface satisfaction against the actual method sets and compile the affected packages. Where a client omits a tool, use go doc, go list, source inspection and tests. Diagnostics do not prove runtime behavior.

In the selected Go module, with its pinned toolchain and local binaries on PATH, run `staticcheck ./...` for relevant Go changes. Investigate each result. For dependencies or security-sensitive paths use `govulncheck ./...` and record the database, scope and reachable findings. Prefer `gotestsum --format short -- ./...` for concise output. Preserve all test flags and retain plain go test. Use [debugging](../debugging/SKILL.md) for a targeted Delve session.

## Local code map

For a cross-package question, review the exact input list first. Stage only selected tracked Go source in a fresh ignored directory under `.tools`. Do not index the checkout, generated code, private records, credentials, settings or other worktrees. Reject symlinks and unexpected paths. Use a clean environment without API keys. Keep all output disposable.

Use `git archive HEAD --` with the explicitly reviewed file paths, inspect the archive listing before extraction, and set `.graphifyignore` to exclude environment files, kubeconfigs, agent settings, tool caches and generated output. Use `GRAPHIFY_BACKEND=none graphify extract` on only that staged source with `--code-only`; query the resulting local graph by an actual symbol. There are no committed Go files to index in the engineering bootstrap.

Confirm the input count and zero document or image extraction. Treat edges as hints. Check relevant relationships against source and Go APIs. Refresh only after relevant changes. Never enable semantic extraction, cloud storage, hooks or a watcher.
