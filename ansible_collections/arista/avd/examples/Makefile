EXAMPLE_DIRS := $(patsubst %/build.yml,%,$(wildcard */build.yml))
ANSIBLE_OPTIONS ?=

.PHONY: help
help: ## Display help message.
	@grep -E '^[a-zA-Z0-9_-]+:.*## ' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*## "}; {printf "%-20s %s\n", $$1, $$2}'

.PHONY: build
build: ## Run build.yml in every example folder. Pass extra arguments with ANSIBLE_OPTIONS="<options>".
	@set -e; \
	for example in $(EXAMPLE_DIRS); do \
		echo "Building $$example"; \
		(cd "$$example" && ansible-playbook build.yml $(ANSIBLE_OPTIONS)); \
	done
