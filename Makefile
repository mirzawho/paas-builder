.DEFAULT_GOAL := help
GO := GOTOOLCHAIN=go1.27.5 go

.PHONY: help check
help:
	@printf '%s\n' 'make check        Validate the agentic engineering infrastructure.' \
		'make dev-versions Show pinned optional developer tools.' \
		'make dev-tools    Install optional Go tools without overwriting unrelated files.'

check:
	python3 -B scripts/check-docs.py
	python3 -B scripts/check-agentic.py
	python3 -B scripts/test-agentic.py
	python3 -B scripts/test-dev-tools.py

# Optional developer binaries live outside the module dependency graph.
DEV_BIN := $(abspath .tools/bin)
GRAPHIFY := graphifyy==0.9.100
KIND_NODE_IMAGE := kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5
DEV_TOOLS := golang.org/x/tools/gopls@v0.25.0 \
	honnef.co/go/tools/cmd/staticcheck@v0.8.2 \
	golang.org/x/vuln/cmd/govulncheck@v1.11.0 \
	sigs.k8s.io/kind@v0.33.0 \
	gotest.tools/gotestsum@v1.13.0 \
	github.com/go-delve/delve/cmd/dlv@v1.28.0

.PHONY: dev-tools dev-versions
dev-versions:
	@printf "%s\n" $(DEV_TOOLS) $(GRAPHIFY) $(KIND_NODE_IMAGE)

dev-tools:
	@set -eu; failed=0; suffix=$$($(GO) env GOEXE); \
	dir="$(DEV_BIN)"; \
	if test -L "$$dir" || test -L "$$(dirname "$$dir")"; then \
		printf 'Refusing symbolic link in tool directory: %s\n' "$$dir" >&2; exit 1; \
	fi; \
	mkdir -p "$$dir"; \
	for spec in $(DEV_TOOLS); do \
		pkg=$${spec%@*}; version=$${spec##*@}; bin="$$dir/$${pkg##*/}$$suffix"; \
		if test -L "$$bin" || test -e "$$bin"; then \
			state=conflict; \
			if ! test -L "$$bin" && test -f "$$bin" && test -x "$$bin" && \
				info=$$($(GO) version -m "$$bin" 2>/dev/null); then \
				state=$$(printf '%s\n' "$$info" | awk -v pkg="$$pkg" -v version="$$version" '\
					$$1 == "path" && $$2 == pkg { found = 1 } \
					$$1 == "mod" && ($$2 == pkg || index(pkg, $$2 "/") == 1) && $$3 ~ /^v[0-9]/ { installed = $$3 } \
					END { print !found || !installed ? "conflict" : (installed == version ? "reuse" : "update") }'); \
			fi; \
			case "$$state" in \
				reuse) printf 'Reusing %s\n' "$$spec"; continue ;; \
				update) ;; \
				*) printf 'Tool collision at %s for %s; existing entry preserved\n' "$$bin" "$$spec" >&2; \
					failed=1; continue ;; \
			esac; \
		fi; \
		GOBIN="$$dir" $(GO) install "$$spec" || { \
			printf 'Failed to install %s\n' "$$spec" >&2; failed=1; \
		}; \
	done; exit "$$failed"
