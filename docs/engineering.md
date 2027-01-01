# Portable engineering workflow

Start with a normal clone or Git worktree. For a first contribution, follow the [local checks](../CONTRIBUTING.md#local-checks). This page explains how agents share the work and how maintainers verify delivery. Open the repository root in a trusted session. Read [AGENTS.md](../AGENTS.md) first. Use [github-task](../.agents/skills/github-task/SKILL.md) for issue selection and delivery. The four files in `.agents/roles` describe the project roles. Agent Skills use the shared SKILL.md format. No local service, shared checkout or database is required.

For writing or translating, use [technical-writing](../.agents/skills/technical-writing/SKILL.md) with the [contribution guide](../CONTRIBUTING.md). Load [readme-writing](../.agents/skills/readme-writing/SKILL.md) only for the root README and its language editions.

Use [setup-tooling](../.agents/skills/setup-tooling/SKILL.md) to install optional developer tools and register Gopls locally. Keep per-checkout configuration and generated files outside commits.

## Native adapters

| Harness | Discovery and invocation | Permission boundary |
| --- | --- | --- |
| Claude Code | CLAUDE.md imports AGENTS.md. Use the named agents in .claude/agents and invoke a relevant skill by name. Relative directory links under .claude/skills expose the canonical skills. | Planner and Reviewer have inspection tools. Verifier can run Bash. Use a disposable checkout for verification. Tool lists do not provide filesystem isolation. |
| Codex | AGENTS.md and .agents/skills are project inputs. Ask for the named role in .codex/agents. If unavailable, use a separate execution with explicit instructions to read the canonical role. | Subagents inherit the parent sandbox. Use a separate read-only session for review, such as `codex exec --sandbox read-only --no-subagents`. TOML instructions do not grant or enforce isolation. |
| OpenCode | Use AGENTS.md, .agents/skills and the subagents in .opencode/agents. Request the role by name in the main session. | V2 permissions deny edits and shell for Planner and Reviewer. Verifier denies edit tools but can run shell tests in a disposable checkout. Check effective rules before relying on them. |

Adapters only identify the role, point to its shared instructions and narrow tools where supported. Verify discovery in the installed client. If links or native skills are unavailable, read the named SKILL.md directly. Claude Code and OpenCode reviewers without shell can inspect supplied source and evidence. For the final verdict use a separate independent reviewer with read-only Git access, either a sandboxed session or a human reviewer. That reviewer must inspect the actual checkout and complete diff. A supplied diff alone cannot establish its revision. Use only trusted credentials and never pass private evidence to an unapproved provider. Keep privileged publication separate from contributed code.

## Authority and continuity

The authenticated owner instruction names the bounded task or stage, accepted contract where applicable, starting commit and permitted operations. A standalone engineering bootstrap does not establish a product stage. Retain the original instruction through the trusted channel. Check the live gate and ancestry on resume. A shared account, copied note or locally generated digest cannot authenticate the owner. If the original grant cannot be verified, pause mutations. Do not ask again for ordinary choices within a verified grant.

GitHub holds task scope, parents, dependencies and lifecycle labels. Git holds history. Use the issue and PR for public progress. Keep private evidence outside the checkout. A handoff needs the repository, issue, authorized stage, branch and worktree, PR, revision, completed and remaining work, checks, findings, blockers and next action. Inspect live state before retrying an uncertain operation.

## Delivery checks

Use [testing](../.agents/skills/testing/SKILL.md) and [code-review](../.agents/skills/code-review/SKILL.md). Require independent reports for the exact base and head. Record the execution context, coverage, skipped cases and resolved findings. A changed pair requires fresh evidence. An agent report is not a human GitHub approval.

Run `python3 scripts/check-pr.py PR BASE HEAD` from the trusted checkout. Replace `PR` with the pull request number and `BASE` and `HEAD` with the full reviewed commit IDs. Use the helper only for a ready pull request. Verify the applicable authorization before any mutation.

For authorized delivery, recheck the current issue, completed prerequisites, permission to merge, local checks, independent evidence, intended diff, sensitive-data exclusions and any outstanding owner decisions. Inspect the live PR and verify the following using GitHub or the read-only check in scripts/check-pr.py from a trusted checkout.

- Repository 1519839337, same-repository branch, open non-draft PR targeting main, exact base and head, clean mergeability, no outstanding change requests or unresolved threads.
- Protected main still matches the reviewed base. Require strict checks, enforced administration, no force pushes, deletions or bypass. Verify that the configured required check is Validate product files from GitHub Actions app 15368.
- Require the matching pull_request run for the active workflow resolved by `ci.yml` at .github/workflows/ci.yml. Read every page of runs and checks. Reject incomplete or duplicate records. Use the highest workflow run number for that PR and head, and its current attempt. Match the repository, branch, recorded base and head, attempt, check suite, job and check URLs. Ignore superseded runs and checks. Never fall back to an older success when the latest run is pending, cancelled or failed. Reject a run for an earlier base even if the head matches. Compare the head workflow bytes with the trusted SHA-256 in scripts/check-pr.py. Inspect the actual commands, pinned actions and any changed test entry points. Review a changed workflow independently before updating the trusted digest. Require successful checkout, Python setup, Go setup and proposed revision validation. Reject missing, skipped, failed, stale or ambiguous evidence. A cached module or build is not a test result.

Check any additional task-specific workflows and acceptance evidence separately. The helper verifies remote facts only. It does not authorize work, identify a reviewer or perform merges. Shared owner credentials cannot enforce independent review server-side. Use the expected-head operation in github-task and read back the result. Follow the release skill for separately authorized publication.

## References

[AGENTS.md](https://agents.md/) · [Agent Skills](https://agentskills.io/specification) · [Claude Code instructions](https://code.claude.com/docs/en/memory) · [Claude Code skills](https://code.claude.com/docs/en/skills) · [Claude Code agents](https://code.claude.com/docs/en/sub-agents) · [Codex agents](https://developers.openai.com/codex/subagents/) · [Codex skills](https://developers.openai.com/codex/skills/) · [OpenCode agents](https://opencode.ai/docs/agents/) · [OpenCode skills](https://opencode.ai/docs/skills/) · [OpenCode permissions](https://opencode.ai/docs/permissions/) · [GitHub dependencies](https://docs.github.com/en/rest/issues/issue-dependencies) · [Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [Expected-head merge](https://cli.github.com/manual/gh_pr_merge)

## Product boundary

Builder takes source with an explicit `paas.yaml` and is intended to publish a container image to a registry. Deployment goes through the Operator using the image reference. Builder does not directly manage Kubernetes application workloads or own customer authorization and billing.

Only the engineering foundation is implemented here. No Builder White Paper, Yellow Paper, build runner, VM isolation guarantee, disk-quota implementation or image publication service is established by this import. Runtime work needs the actual accepted Builder contract. The retained api-design and kubernetes-operator skills are upstream references for separately authorized Operator integration work, not permission to add Operator responsibilities to Builder.

## Developer tools

Required checks use Git, Make, Python 3.11 or newer, PyYAML 6.0.3 and Go. CI pins Python 3.13 and Go 1.27.5. The local installer regression uses the installed Go compiler only to produce a synthetic binary; downloads are stubbed. No runtime module is required.

The root Makefile preserves the upstream optional developer tool installer and pins. Run `make dev-versions` for the inventory and `make dev-tools` to install or reuse the six Go binaries in `.tools/bin`. Unknown files, directories and symbolic links at tool destinations are preserved and reported as collisions. Keep Go checksum verification enabled.

Use [setup-tooling](../.agents/skills/setup-tooling/SKILL.md) for native client registration. Gopls is optional: the launcher selects a tracked Go module, requires `PAAS_GO_MODULE` when selection is ambiguous, and reports the absence of a module in this bootstrap. Keep client-specific MCP settings local and `required = false` for Codex.

For Graphify, reuse the matching isolated `graphifyy` distribution or install the exact pin with `uv tool install "$(make -s dev-versions | grep '^graphifyy==')"`. Never enable cloud extraction, hooks, watchers or automatic indexing. Use the [local-only source procedure](../.agents/skills/go-development/SKILL.md#local-code-map). Kubernetes tools and the pinned kind image are optional integration tools, not Builder runtime dependencies or a compatibility claim.

## Validation limits

`make check` validates documentation, the complete skill/role/adapter inventory, symbolic links, YAML/TOML, privacy exclusions, PR verification regressions, module discovery and installer collision handling. It does not launch Claude Code, Codex or OpenCode, install optional tools, prove a build sandbox, run a Builder build or publish an image.

The read-only PR helper fails closed when review evidence, matching CI or strict branch protection is absent. Copying source cannot configure server-side branch protection or authenticate an independent reviewer. Configure and verify those repository settings before a guarded merge; never substitute a green infrastructure check for that gate.

## Upstream import

Imported from `mirzawho/paas-engine` at `dab50685b751a02926def0c9a1fc71be88e78d32d86921aef83a54fd25298030`. The [source revision](https://github.com/mirzawho/paas-engine/commit/dab50685b751a02926def0c9a1fc71be88e78d32d86921aef83a54fd25298030) is fixed, not a moving branch.

All 13 skills, four canonical roles, 12 native role adapters and 13 Claude skill symlinks are retained. Shared roles and native adapters are unchanged. Repository identities, Builder-facing instructions, validation entry points and Go-module discovery are adapted. The optional Go tool installer and its collision regressions are retained at the repository root. The full writing, localization and terminology standards remain available with upstream examples identified.

Operator runtime code, release workflows, deployment fixtures, historical task state and private sessions were not imported. Links to omitted Operator documents resolve to the pinned upstream source. Source provenance and per-file adaptation status are recorded in `scripts/agentic-upstream.json`. Apache-2.0 license text is preserved.
