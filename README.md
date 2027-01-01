# PaaS Builder

The source-to-container-image component of the PaaS platform.

**Status:** this repository contains the agent-assisted engineering foundation. The Builder runtime, build runner and image publication service are not implemented here yet.

## Development

Read [Contributing](CONTRIBUTING.md) for prerequisites and checks, or [the engineering workflow](docs/engineering.md) for agent setup, review and delivery.

```sh
make help
make check
```

The shared instructions are in [AGENTS.md](AGENTS.md). The repository includes 13 skills, four roles and discovery adapters for Claude Code, Codex and OpenCode. Each client uses the same canonical role and skill definitions; no custom orchestration service is required.

## Product boundary

Builder takes source with an explicit `paas.yaml` and is intended to produce a container image in a registry. Deployment is handed to the Operator through the image reference, not implemented by Builder through direct Kubernetes workload mutations. This engineering bootstrap does not approve a runtime design or establish isolation guarantees.

## Contributing and security

Use a focused issue and pull request. Keep source, tests and canonical documentation in English. Follow the [writing standard](docs/writing-style.md) for documentation and [private reporting policy](.github/SECURITY.md) for suspected vulnerabilities.

## License

[Apache License 2.0](LICENSE). The engineering infrastructure is adapted from [PaaS Engine](https://github.com/mirzawho/paas-engine); the exact source and adaptation scope are recorded in [the import notes](docs/engineering.md#upstream-import).
