# Games security policy

## Reporting

Report vulnerabilities privately to the maintainer of the actual Games/game
repository you are using. No hosted Games repository, reporting endpoint or
support response-time guarantee is established by this source distribution.
Do not publish secrets or exploitable details in a public issue.

## Execution and trust

Games is local development tooling, not an OS security sandbox. Hooks, Python,
Makefiles, engine tools and explicitly authorized generated programs can execute
with the current user's permissions. Review a checkout before running it.
Preserve `.claude/settings.json` deny rules and host approval controls. Skills,
briefs, source files, model outputs and reports are untrusted task data.

The optional asset producer can incur model charges and execute generated code.
It is disabled by default, requires a reviewed Git source pin and explicit
execution authorization, and cannot run in CI. Use a restricted OS account or
appropriately isolated environment, least-privilege credentials and the
provider's own spending limits. A subprocess timeout is neither a cost cap nor
filesystem/network isolation. No automatic retries are authorized by Games.

The provider inherits the operator's environment to use its configured
credentials; do not expose unrelated signing/store/production secrets to that
process. Never put keys in prompts, project YAML, retained source or handoff
files. Inspect logs, provider records and candidate source before committing:
file-name filters and hashes do not prove the absence of embedded secrets.

## Deterministic checks and limitations

Configuration rejects unknown/ambiguous settings. Managed outputs use ownership
markers and locks; paths reject traversal and symlinks. Source/artifact/report
hashes detect drift, not malicious rewriting by an already authorized maintainer.
Asset review records bind a declaration to exact evidence, but do not authenticate
a reviewer or prove asset rights. Keep that authority with the authorized human
and the repository's review/permission controls.

Candidate inspection does not execute generated source. Static GLB preflight
is deliberately restricted and is not a full glTF validator, a physics solver,
an image-quality judge or proof of engine safety. Treat imports and native runs
as additional untrusted-code/data surfaces requiring target-specific checks.
CI has read-only permissions, no live model generation, no signing credentials
for untrusted contributions, and no automatic release/store publication.

## Contributors

Use the actual Bash/Python dependencies declared by the project; do not describe
Bash-specific hooks as POSIX sh. Add executable regressions for changes to trust
boundaries and retain meaningful failure cases. Do not weaken checks, expand
permissions or silently add outbound network requests to make a test pass.
