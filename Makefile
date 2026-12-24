.DEFAULT_GOAL := help

# Python is the portable implementation; Make is the convenient command surface.
# On Windows use Git Bash + GNU Make, or the equivalent Python commands.
# The python.org Windows installer provides python (and py), not python3.
ifeq ($(OS),Windows_NT)
PYTHON ?= python
else
PYTHON ?= python3
endif
# Resolved when a recipe runs, so "make install check" uses the environment that install just made.
RUNTIME = $(or $(firstword $(shell ls .venv/bin/python .venv/Scripts/python.exe 2>/dev/null)),$(PYTHON))
GAMES = "$(RUNTIME)" tools/games_cli.py

# $(call require,NAME,example): stop with a usage line when an argument is missing.
require = @test -n "$($(1))" || { echo "error: set $(1), e.g. make $@ $(1)=$(2)"; exit 1; }
# npm targets exist only for a game with a package.json (the ThreeNative starter).
require_npm = @test -f package.json || { echo "error: no package.json; this game does not use npm"; exit 1; }; \
	command -v npm >/dev/null 2>&1 || { echo "error: Node 24 with npm is required - https://nodejs.org"; exit 1; }
require_modules = @test -d node_modules || { echo "error: game packages are not installed (run: make game-install)"; exit 1; }

.PHONY: asset-doctor asset-generate asset-collect asset-verify asset-stage assets-check
.PHONY: help install doctor lint test check build clean clean-all init framework-sync
.PHONY: game-install game-dev game-playtest game-doctor game-validate game-test game-build game-package evidence-check

help: ## Show the supported commands.
	@"$(PYTHON)" tools/bootstrap.py help

install: ## Create a local virtual environment and install pinned dependencies.
	"$(PYTHON)" tools/bootstrap.py install

doctor: ## Inspect framework prerequisites; does not install engines or SDKs.
	$(GAMES) doctor

lint: ## Validate config, framework structure, catalogs, and shell syntax.
	$(GAMES) lint

test: ## Run the executable framework regression suite.
	$(GAMES) test

check: ## Run lint and the framework regression suite.
	$(GAMES) check

build: check ## Build reproducible versioned template and plugin archives with checksums.
	$(GAMES) build

clean: ## Remove managed builds, distributions, and disposable project caches.
	"$(PYTHON)" -B tools/bootstrap.py clean

clean-all: ## Run clean, then remove .venv, node_modules and the engine cache. Restore: make install game-install.
	"$(PYTHON)" -B tools/bootstrap.py clean-all

init: ## Install a template into a new directory: make init DEST=/path/my-game.
	$(call require,DEST,../my-game)
	$(GAMES) init --dest "$(DEST)"

framework-sync: ## Update this game's framework files from a template: make framework-sync SOURCE=../games [APPLY=1] [BASE=<commit>] [TAKE="path ..."]
	$(call require,SOURCE,../games)
	"$(RUNTIME)" "$(SOURCE)/tools/games_cli.py" --root . framework-sync --source "$(SOURCE)" $(if $(BASE),--base-ref "$(BASE)",) $(foreach path,$(TAKE),--take "$(path)") $(if $(filter 1,$(APPLY)),--apply,)

# -----------------------------------------------------------------------------
# Local CI and releases. There are no hosted workflows: .githooks/pre-push runs "ci"
# and "security" before every push, and "release" uploads from this machine.
# -----------------------------------------------------------------------------

CI_TOOLS = pre-commit gitleaks trivy
LINUX_IMAGE ?= python:3.10-bookworm
TRIVY = trivy fs . --quiet --skip-dirs node_modules --skip-dirs .venv --skip-dirs build --skip-dirs dist
# $(call need,tool): stop when a scanner is missing; an unavailable check is never a pass.
need = @for tool in $(1); do command -v $$tool >/dev/null 2>&1 || { echo "error: $$tool is not installed (run: make ci-tools)"; exit 1; }; done

.PHONY: ci ci-game ci-linux ci-tools security audit release

ci: check ci-game ## Run every local test and build gate.

ci-game: # Validate, test, build and recheck the primary target.
	@if test -z "$$("$(RUNTIME)" tools/games/config.py --ci effective testing.report)"; then echo "NOT RUN: game gates; tests are not configured yet (run /test-setup)."; exit 0; fi; \
	set -e; target="$$("$(RUNTIME)" tools/games/config.py --ci effective platform.primary_test_target)"; \
	if test -f package.json && ! test -d node_modules; then echo "error: game packages are not installed (run: make game-install)"; exit 1; fi; \
	for step in "validate --game" "game-test" "game-build --target $$target" "evidence-check --target $$target"; do \
		"$(RUNTIME)" tools/games_cli.py $$step --ci; \
	done

ci-linux: ## Run the framework checks on Linux with the oldest supported Python (Docker).
	$(call need,docker)
	git ls-files -z --cached --others --exclude-standard | COPYFILE_DISABLE=1 tar --no-xattrs --null -T - -cf - | docker run --rm -i $(LINUX_IMAGE) bash -euc '\
		mkdir /src && cd /src && tar xf - && pip install -q --disable-pip-version-check --root-user-action=ignore -r requirements.txt && python tools/games_cli.py check'

security: ## Scan for secrets and vulnerable packages.
	$(call need,gitleaks trivy)
	@if git rev-parse --git-dir >/dev/null 2>&1; then gitleaks detect --source . --redact --no-banner; else gitleaks detect --source . --no-git --redact --no-banner; fi
	$(TRIVY) --scanners vuln,secret,misconfig --severity HIGH,CRITICAL --exit-code 1

audit: security ## Run security, then fail on a vulnerability of any severity.
	$(TRIVY) --scanners vuln,misconfig --exit-code 1

release: ci security ## Rehearse a GitHub release from this machine. Publish it: make release PUBLISH=1.
	$(GAMES) release $(if $(filter 1,$(PUBLISH)),--publish,)

ci-tools: ## Install the local check tools with Homebrew.
	@command -v brew >/dev/null 2>&1 || { echo "error: Homebrew is required, or install yourself: $(CI_TOOLS)"; exit 1; }
	@for tool in $(CI_TOOLS); do command -v $$tool >/dev/null 2>&1 || brew install $$tool; done
	@echo "Installed: $(CI_TOOLS)"

game-install: ## Install the game's locked npm packages (ThreeNative; needs Node 24).
	$(require_npm)
	npm ci --ignore-scripts --no-audit --no-fund

game-dev: ## Play the game with live reload.
	$(require_npm)
	$(require_modules)
	npm run dev

game-playtest: ## Play build/web/game in a real browser and check it (needs a GPU and a display).
	$(require_npm)
	$(require_modules)
	@test -f build/web/game/index.html || { echo "error: no web build (run: make game-build TARGET=web)"; exit 1; }
	npm run playtest

game-doctor: ## Check the installed engine and toolchain: make game-doctor TARGET=web.
	$(call require,TARGET,web)
	$(GAMES) doctor --game --target "$(TARGET)"

game-validate: ## Validate the selected engine, target declarations, and real export profiles.
	$(GAMES) validate --game

game-test: ## Execute configured tests and smoke check; reject zero-test reports.
	$(GAMES) game-test

game-build: ## Build one unsigned candidate: make game-build TARGET=web.
	$(call require,TARGET,web)
	$(GAMES) game-build --target "$(TARGET)"

game-package: ## Archive verified candidate and evidence with file modes: make game-package TARGET=web.
	$(call require,TARGET,web)
	$(GAMES) game-package --target "$(TARGET)"

evidence-check: ## Verify fresh test/build evidence: make evidence-check TARGET=web.
	$(call require,TARGET,web)
	$(GAMES) evidence-check --target "$(TARGET)"


asset-doctor: ## Inspect the optional pinned 3DCodeVerse environment; no generation.
	$(GAMES) asset-doctor

asset-generate: ## Preview an approved request; execute only with EXECUTE=1 (never in CI).
	$(call require,REQUEST,design/assets/requests/ASSET-001.yaml)
	$(GAMES) asset-generate --request "$(REQUEST)" $(if $(filter 1,$(EXECUTE)),--execute,)

asset-collect: ## Validate and collect explicit run outputs: REQUEST=... HANDOFF=...
	$(call require,REQUEST,design/assets/requests/ASSET-001.yaml)
	$(call require,HANDOFF,design/assets/handoffs/ASSET-001.yaml)
	$(GAMES) asset-collect --request "$(REQUEST)" --handoff "$(HANDOFF)"

asset-verify: ## Recheck a candidate's hashes and geometry budgets: CANDIDATE=...
	$(call require,CANDIDATE,build/asset-candidates/<name>)
	$(GAMES) asset-verify --candidate "$(CANDIDATE)"

asset-stage: ## Stage reviewed GLB data without overwriting: CANDIDATE=... REVIEW=...
	$(call require,CANDIDATE,build/asset-candidates/<name>)
	$(call require,REVIEW,design/assets/reviews/ASSET-001.yaml)
	$(GAMES) asset-stage --candidate "$(CANDIDATE)" --review "$(REVIEW)"

assets-check: ## Verify all staged asset evidence offline; never invoke a model.
	$(GAMES) assets-check

# -----------------------------------------------------------------------------
# GitHub — CLI auth, local repo init, gh repo create, push (override as needed)
# -----------------------------------------------------------------------------

GITHUB_ORG  ?= devsolux
# Defaults to this folder's name, so a game made with `make init` never targets
# the template's own repository by accident.
GITHUB_REPO ?= $(notdir $(CURDIR))
GITHUB_FULL ?= $(GITHUB_ORG)/$(GITHUB_REPO)
# Fallback if you add origin by hand instead of gh repo create:
GIT_REMOTE_SSH ?= git@github.com:$(GITHUB_FULL).git

.PHONY: git-check github-check github-auth git-init git-main github-initial-commit \
	github-repo-create github-remote-ssh github-verify github-pull github-push github-bootstrap git-hooks

git-check:
	@command -v git >/dev/null 2>&1 || { echo "error: git is required"; exit 1; }

github-check: git-check
	@command -v gh >/dev/null 2>&1 || { echo "error: GitHub CLI (gh) is required — https://cli.github.com"; exit 1; }

github-auth: github-check ## Log in to GitHub (once per machine).
	gh auth login

# Use the repository's git hooks (.githooks/) for every commit, from any tool.
git-hooks: git-check ## Enable the git hooks: message check, fast commit checks, full push gate.
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository (run: make git-init)"; exit 1; }
	git config core.hooksPath .githooks

git-init: git-check ## Create the local Git repository on branch main.
	@if test -d .git; then \
		echo "Git repository already initialized (.git exists)."; \
	else \
		git init -b main; \
		echo "Initialized empty Git repository (branch: main)."; \
	fi
	@git config core.hooksPath .githooks

# Ensure current branch is named main (no-op if already main)
git-main:
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository (run: make git-init)"; exit 1; }
	@BRANCH=$$(git symbolic-ref --short HEAD 2>/dev/null || true); \
	if [ -z "$$BRANCH" ]; then \
		git symbolic-ref HEAD refs/heads/main && echo "Default branch set to main (no commits yet)."; \
	elif [ "$$BRANCH" != "main" ]; then \
		git branch -M main && echo "Renamed branch to main."; \
	else \
		echo "Already on branch main."; \
	fi

# First commit only when there is no history yet
github-initial-commit:
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository (run: make git-init)"; exit 1; }
	@if git rev-parse HEAD >/dev/null 2>&1; then \
		echo "Repository already has commits; skipping initial commit."; \
	else \
		git add -A && \
		if git diff --cached --quiet; then \
			echo "Nothing staged to commit; add files or adjust .gitignore, then commit manually."; \
			exit 1; \
		fi && \
		git commit -m "chore: initial commit" && \
		echo "Created initial commit."; \
	fi

# Create private repo on GitHub and set origin (skips if origin already exists)
github-repo-create: github-check ## Create the private GitHub repository and set origin.
	@if git remote get-url origin >/dev/null 2>&1; then \
		echo "Remote origin already exists:"; \
		git remote -v; \
		echo "Skipping gh repo create. Run: make github-push"; \
	else \
		gh repo create $(GITHUB_FULL) --private --source=. --remote=origin --push; \
	fi

# Optional: add SSH remote by hand (only if origin is missing)
github-remote-ssh: github-check
	@if git remote get-url origin >/dev/null 2>&1; then \
		echo "Remote origin already set:"; git remote -v; exit 1; \
	fi
	git remote add origin "$(GIT_REMOTE_SSH)"
	@echo "Added origin $(GIT_REMOTE_SSH) — run: git push -u origin main"

github-verify: git-check ## Show the remote and branches.
	@echo "=== git remote -v ==="
	@git remote -v
	@echo ""
	@echo "=== git branch ==="
	@git branch -a

# Fetch origin/main and update the local main branch only when GitHub has a newer commit.
# - Same commit: no-op.
# - Local commits ahead of origin/main: no-op; use github-push when ready.
# - Remote commits ahead of local main: fast-forward only.
# - Diverged history or a dirty worktree during an update: stop without changing files.
github-pull: git-check ## Fast-forward main from GitHub; never overwrites local work.
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository"; exit 1; }
	@git remote get-url origin >/dev/null 2>&1 || { echo "error: no origin remote (run: make github-repo-create or github-remote-ssh)"; exit 1; }
	@BRANCH=$$(git symbolic-ref --quiet --short HEAD 2>/dev/null || true); \
	if [ "$$BRANCH" != "main" ]; then \
		echo "error: github-pull expects branch main (current: $${BRANCH:-detached})"; \
		exit 1; \
	fi
	@# Stop on a lock instead of deleting it: it may belong to a live git process.
	@if test -f .git/index.lock; then \
		echo "error: .git/index.lock exists. Another git process may be running; deleting its lock can corrupt the index."; \
		echo "       If no git process is running, remove .git/index.lock yourself and rerun."; \
		exit 1; \
	fi
	@git fetch origin main
	@REMOTE=$$(git rev-parse --verify refs/remotes/origin/main 2>/dev/null || true); \
	LOCAL=$$(git rev-parse --verify HEAD 2>/dev/null || true); \
	if [ -z "$$REMOTE" ]; then \
		echo "No commit found on origin/main; nothing to pull."; \
	elif [ -z "$$LOCAL" ]; then \
		if [ -n "$$(git status --porcelain)" ]; then \
			echo "error: local repository has no commit and the worktree is not clean; refusing to overwrite files"; \
			exit 1; \
		fi; \
		git checkout -B main origin/main && \
		echo "Updated main to remote commit $$REMOTE."; \
	elif [ "$$LOCAL" = "$$REMOTE" ]; then \
		echo "Already up to date ($$LOCAL); no committed change on GitHub."; \
	elif git merge-base --is-ancestor "$$REMOTE" "$$LOCAL"; then \
		echo "Local main contains origin/main and has committed changes; nothing to pull."; \
	elif git merge-base --is-ancestor "$$LOCAL" "$$REMOTE"; then \
		if [ -n "$$(git status --porcelain)" ]; then \
			echo "error: origin/main has a newer commit, but the worktree is not clean; commit or stash local changes first"; \
			exit 1; \
		fi; \
		git merge --ff-only origin/main && \
		echo "Updated main: $$LOCAL -> $$REMOTE"; \
	else \
		echo "error: local main and origin/main have diverged; resolve with an explicit merge or rebase"; \
		exit 1; \
	fi

# Pushes main. Commit first with git commit and a Conventional Commits message
# (CLAUDE.md "Git: main only"); uncommitted work is refused, never committed under
# a timestamp. Shortcut that commits everything with an explicit message, which
# the commit-msg hook validates: make github-push GITHUB_COMMIT_MSG='fix: what changed'
GITHUB_COMMIT_MSG ?=
# Read from the environment below, so quotes in a message are never shell code.
export GITHUB_COMMIT_MSG

github-push: git-check ## Push committed work on main to GitHub.
	@git rev-parse --git-dir >/dev/null 2>&1 || { echo "error: not a git repository"; exit 1; }
	@git remote get-url origin >/dev/null 2>&1 || { echo "error: no origin remote (run: make github-repo-create or github-remote-ssh)"; exit 1; }
	@# Stop on a lock instead of deleting it: it may belong to a live git process.
	@if test -f .git/index.lock; then \
		echo "error: .git/index.lock exists. Another git process may be running; deleting its lock can corrupt the index."; \
		echo "       If no git process is running, remove .git/index.lock yourself and rerun."; \
		exit 1; \
	fi
	@BRANCH=$$(git symbolic-ref --quiet --short HEAD 2>/dev/null || true); \
	if [ "$$BRANCH" != "main" ]; then \
		echo "error: github-push pushes main only (current: $${BRANCH:-detached}); see CLAUDE.md 'Git: main only'"; \
		exit 1; \
	fi
	@if [ -n "$$(git status --porcelain)" ]; then \
		if [ -n "$$GITHUB_COMMIT_MSG" ]; then \
			git add -A && git commit -m "$$GITHUB_COMMIT_MSG" || exit 1; \
		else \
			echo "error: uncommitted changes. Commit them with a Conventional Commits message first,"; \
			echo "       or run: make github-push GITHUB_COMMIT_MSG='fix: what changed'"; \
			git status --short; \
			exit 1; \
		fi; \
	fi
	git push -u origin main

# Full flow (sequential — safe with make -j): init → main → commit → gh create → verify
github-bootstrap: ## Set up Git, create the GitHub repository and push, in one step.
	@$(MAKE) github-check
	@$(MAKE) git-init
	@$(MAKE) git-main
	@$(MAKE) github-initial-commit
	@$(MAKE) github-repo-create
	@$(MAKE) github-verify
