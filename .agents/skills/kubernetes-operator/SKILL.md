---
name: kubernetes-operator
description: Design, implement or inspect reconciliation, workload ownership, lifecycle, status and Kubernetes recovery.
---

# Reconcile observed state

**Scope in PaaS Builder:** this skill is retained for explicitly authorized Operator integration or upstream reference work. The Operator commands and contract below belong to a separate PaaS Engine checkout. They do not authorize direct Kubernetes management from Builder or define the `paas.yaml` contract. For Builder work use the accepted Builder contract and [product boundary](../../../docs/engineering.md#product-boundary).

Use the [reconciliation contract](https://github.com/mirzawho/paas-engine/blob/dab50685b751a02926def0c9a1fc71be88e78d32d86921aef83a54fd25298030/docs/papers/yellow-paper.md#reconciliation-and-resource-ownership), [lifecycle](https://github.com/mirzawho/paas-engine/blob/dab50685b751a02926def0c9a1fc71be88e78d32d86921aef83a54fd25298030/docs/papers/yellow-paper.md#application-lifecycle) and pinned controller-runtime APIs. Check which proposals are approved before coding. Start with `git grep -n 'observedGeneration' -- docs/papers` at the root.

Map watches to affected keys. Treat cached events as hints. Reread authoritative identity, intent and resource versions before sensitive writes and after conflicts. Verify UID, namespace, ownership and deletion state. Never adopt a foreign object by name. Respect namespace boundaries for owner references. Make repeated reconciliation a no-op. Reconstruct progress after restart. Use finalizers only for necessary cleanup with an explicit removal condition.

Use native Deployment rollout and scaling. Check stop intent before resolving dependencies. Observe owned descendants and terminating Pods before reporting a completed drain. Recheck the current target before starting. Correlate independent generations and actual rollout evidence. Keep previous configuration protected and Secret inputs confidential. Avoid automatic rollback or spec rewrites.

From modules/operator run `make test-integration` for API changes. For workloads require the issue's disposable-cluster matrix, including drift, stale events, partial failure and restart. Return actual observations, remaining uncertainty and recovery evidence.

Use the [disposable kind procedure](../testing/SKILL.md#disposable-workload-checks) for authorized workload verification. Use envtest for API behavior. Compare Deployment revisions, Pod scheduling, ownership and termination on a real cluster. A node or bootstrap failure leaves workload behavior unverified.
