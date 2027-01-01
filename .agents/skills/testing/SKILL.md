---
name: testing
description: Choose and execute regression, integration, API-server and workload tests or verify acceptance evidence.
---

# Test the claimed behavior

Read the original issue, tests, [pinned dependencies](../../../docs/engineering.md#developer-tools) and [validation limits](../../../docs/engineering.md#validation-limits). Record base, head, environment and clean tree. Use a disposable checkout for independent verification. Keep fixtures synthetic, deterministic and isolated.

Reproduce the defect first where practical. Check success, rejection, state after failure, retries and recovery. Run focused unit cases in the affected package. For this bootstrap run the Python infrastructure tests. Once runtime code exists, run focused tests in its actual module; introduce integration tests with the authorized feature. From the root run `python3 scripts/check-docs.py`, `make check` and `git diff --check`. Verify generated output and inspect skipped cases.

Infrastructure checks do not establish build execution, source isolation, disk quotas, image publication or workload deployment. Report each criterion as PASS with executed evidence, FAIL with an observed failure or NOT VERIFIED with the missing prerequisite. Include the command, environment, result, limitations and exact revision.

For actual Go packages, prefer `gotestsum --format short -- ./...` with the module's pinned toolchain and local tools on PATH. Keep filters, flags, timeout and environment explicit. Use plain go test when unavailable, and staticcheck alongside go vet. No Go runtime tests exist in this bootstrap.

## Disposable workload checks

Only for separately authorized Operator integration checks, use [setup-tooling](../setup-tooling/SKILL.md) and the pinned image in [dev-versions](../../../Makefile). Confirm the runtime is available and supports kind. Use an isolated temporary kubeconfig, a unique name absent from `kind get clusters` and explicit context for every command. Never use a default cluster. For a synthetic probe use a trusted image already present on the verified node. No Operator installation is needed.

```sh
mkdir -p .tools
scratch=$(mktemp -d .tools/kind.XXXXXXXX)
name="paas-$(basename "$scratch" | cut -d. -f2 | tr '[:upper:]' '[:lower:]')"
export KUBECONFIG="$scratch/kubeconfig"
context="kind-$name"
image=$(make -s dev-versions | grep '^kindest/node:')
kind create cluster --name "$name" --kubeconfig "$KUBECONFIG" --image "$image" --wait 120s
kind get nodes --name "$name"
kubectl --kubeconfig "$KUBECONFIG" --context "$context" version
kubectl --kubeconfig "$KUBECONFIG" --context "$context" get nodes
```

Confirm the expected node name, server version and Ready condition before deploying. In the verified context create a synthetic Deployment with a trusted image, observe scheduling and readiness, scale from one to two replicas and verify both Pods. Record failures separately. On success or failure verify the original runtime, cluster name and node identity before `kind delete cluster --name "$name" --kubeconfig "$KUBECONFIG"`. Never delete other clusters. If bootstrap fails, inspect only the disposable node and preserve redacted diagnostics. Report workload behavior as NOT VERIFIED. Operator integration tests must exercise the relevant handoff and workload observations. They do not replace isolated Builder runner tests or authorize Builder to manage Kubernetes workloads.
