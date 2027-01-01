# Contributing

Choose a bounded issue with a reproducible problem and observable acceptance criteria. The current repository contains engineering infrastructure only. Runtime implementation requires the owner's accepted Builder contract; do not import Operator behavior as a Builder requirement.

Use English for code, comments, tests, issues, pull requests and canonical documentation. Reviewed translations of the root README and user guides are welcome. Use [technical-writing](.agents/skills/technical-writing/SKILL.md), the [writing standard](docs/writing-style.md), [glossary](docs/glossary.md) and [localization rules](docs/localization.md). For the root README also use [readme-writing](.agents/skills/readme-writing/SKILL.md).

For agent-assisted work, read [AGENTS.md](AGENTS.md) and [the portable engineering workflow](docs/engineering.md).

## Local checks

Use Git, Make, Python 3.11 or newer with PyYAML 6.0.3, and Go. CI uses Go 1.27.5; local validation reports the actual version used. The installer tests compile a synthetic Go program and stub downloads; they do not install developer tools or require an Operator module.

```sh
python3 -m pip install PyYAML==6.0.3
make help
python3 scripts/check-docs.py
make check
git diff --check
```

The checks validate Markdown links, skill metadata, discovery symlinks, adapter permissions, YAML/TOML syntax, privacy exclusions, PR guard regressions, Go-module discovery and the optional tool installer's collision behavior. They do not prove Builder runtime behavior, live harness invocation, installed optional tools or production isolation.

The [pull request workflow](.github/workflows/ci.yml) runs the same checks on the exact proposed revision. Use the [tool inventory](docs/engineering.md#developer-tools) for optional tooling. Add appropriate behavior tests when runtime code is authorized; do not weaken these checks to make a change pass.

## Issues

Use the [issue chooser](https://github.com/mirzawho/paas-builder/issues/new/choose) for public reports. Choose **Bug report** for a failure, **Feature request** for a new capability, **Enhancement** for an existing feature, **Documentation** for a page or example, **Performance** for a measured regression, or **Technical task** for bounded engineering work. Use a blank issue for other public questions.

Follow the [security policy](.github/SECURITY.md) for a suspected vulnerability. Keep details private.

## Pull requests

GitHub fills the default [pull request template](.github/pull_request_template.md) from the default branch. To select a specific template, append `?template=documentation.md` to the pull request creation URL, or use `&template=documentation.md` if the URL already has a query. Replace the filename with the appropriate template.

- [Feature](.github/PULL_REQUEST_TEMPLATE/feature.md) for new behavior.
- [Bugfix](.github/PULL_REQUEST_TEMPLATE/bugfix.md) for a reproducible defect.
- [Refactor](.github/PULL_REQUEST_TEMPLATE/refactor.md) for an internal change that preserves behavior.
- [Documentation](.github/PULL_REQUEST_TEMPLATE/documentation.md) for guides, papers and examples.
- [Performance](.github/PULL_REQUEST_TEMPLATE/performance.md) for measured improvements.
- [Maintenance](.github/PULL_REQUEST_TEMPLATE/maintenance.md) for tooling, dependencies and repository upkeep.

With GitHub CLI, use `gh pr create --template documentation.md` and complete the resulting body. For a prepared description, use `gh pr create --body-file path/to/description.md`.

Work on a topic branch and open a focused pull request. Include behavior tests for code changes. Keep examples, generated files and documentation consistent with the code. Explain new dependencies and changes to public behavior. List the tested commit, commands, results and any gaps. Request independent review of the current revision and rerun affected checks after edits.

Use synthetic data and disposable test environments. Keep credentials, kubeconfigs, private configuration and application data out of commits, logs and reports.
