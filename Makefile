# Tags a release of Doctrina's plugin and pushes the tag, which starts the Plugin workflow
# (.github/workflows/plugin.yml; README.md, "Release a version"). The workflow releases the plugin
# once a reviewer approves the run in the `release` environment. For maintainers: an agent runs it
# only when the user asks for a release (.claude/rules/commits.md, "Git access").
#
#     make release VERSION=v1.1.0             # tag HEAD and push the tag
#     make release VERSION=v1.1.0 DRY_RUN=1   # check, and print the rest
#
# The tag ruleset blocks moving or deleting a pushed tag, so it first checks what the workflow's
# gate will: that VERSION looks like v1.1.0, that gemini-extension.json at HEAD carries the same
# version, and that HEAD is on the remote's main. It also checks that VERSION is newer than the
# last release, because the plugin branch, which Claude's plugin directory follows, takes each
# release in the order its tag is pushed.

REMOTE ?= origin

# Runs a command and prints it, or with DRY_RUN only prints it, as written.
run = $(if $(DRY_RUN),echo "would run: $(1)",set -x; $(1))

.PHONY: release
release:
	@test -n '$(VERSION)' || { echo 'usage: make release VERSION=v<version> [REMOTE=origin] [DRY_RUN=1]' >&2; exit 1; }
	@echo '$(VERSION)' | grep -Eqx 'v[0-9]+\.[0-9]+\.[0-9]+' || \
	  { echo 'error: a release tag looks like v1.1.0, not $(VERSION)' >&2; exit 1; }
	@held=$$(git show HEAD:gemini-extension.json 2>/dev/null | \
	  python3 -c 'import json, sys; print(json.load(sys.stdin)["version"])' 2>/dev/null); \
	test "$$held" = '$(VERSION:v%=%)' || \
	  { echo "error: gemini-extension.json at HEAD has version $${held:-none}; set it to $(VERSION:v%=%) and commit that first" >&2; exit 1; }
	@git fetch --quiet '$(REMOTE)' main
	@git merge-base --is-ancestor HEAD FETCH_HEAD || { echo "error: HEAD is not on $(REMOTE)'s main, and a release is made from main" >&2; exit 1; }
	@git ls-remote --exit-code --tags '$(REMOTE)' 'refs/tags/$(VERSION)' >/dev/null; \
	case $$? in \
	  0) echo 'error: $(REMOTE) already has the tag $(VERSION)' >&2; exit 1 ;; \
	  2) ;; \
	  *) exit 1 ;; \
	esac
	@latest=$$(git ls-remote --tags --refs '$(REMOTE)' 'v*' | sed 's|.*refs/tags/||' | \
	  grep -Ex 'v[0-9]+\.[0-9]+\.[0-9]+' | sort -V | tail -n 1); \
	if [ -n "$$latest" ] && [ "$$(printf '%s\n' "$$latest" '$(VERSION)' | sort -V | tail -n 1)" != '$(VERSION)' ]; then \
	  echo "error: $(VERSION) is older than $$latest, the last release" >&2; exit 1; \
	fi
	@if git rev-parse --quiet --verify 'refs/tags/$(VERSION)' >/dev/null; then \
	  test "$$(git rev-parse 'refs/tags/$(VERSION)^{commit}')" = "$$(git rev-parse HEAD)" || \
	    { echo 'error: $(VERSION) tags another commit here: remove it with git tag -d $(VERSION)' >&2; exit 1; }; \
	  echo '$(VERSION) already tags HEAD here'; \
	else \
	  $(call run,git tag -a '$(VERSION)' -m 'Doctrina $(VERSION)'); \
	fi
	@$(call run,git push '$(REMOTE)' 'refs/tags/$(VERSION)')
