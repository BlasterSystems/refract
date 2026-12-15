# Dependency and Supply Chain Policy

Use this policy when a change adds, removes, upgrades, or evaluates a dependency, lockfile, build tool, or CI supply chain.

## Principles

- Minimize dependencies. Prefer the standard library, platform capabilities, existing project code, or an existing dependency over a new one.
- Add a dependency only when it lowers total complexity and the benefit is concrete: state its purpose, alternatives considered (including doing without), maintenance and release activity, license, security posture, transitive footprint, and update path.
- Do not externalize trivial helpers or follow a pattern that everything is a package. A small local implementation is often the cheaper, safer choice.
- Prefer maintained, widely used dependencies with clear provenance and compatible licenses. Check for typosquatting, install scripts, network calls at install or build time, and unexpected transitive packages.
- Remove dependencies that are no longer used and check what their removal frees.

## Versions and upgrades

Follow the project's package manager and lockfile conventions. Never hand-edit lockfiles; commit the manifest and lockfile change together.

Choose and change versions deliberately:

- Prefer pinned versions or the project's established range convention. Avoid unpinned git, URL, or branch dependencies unless the reason is recorded.
- Understand the compatibility range (language/runtime, OS, platform) and license before choosing a version.
- Read release notes and migration guides before upgrading; do not bundle unrelated major upgrades with feature work.

Update or upgrade when there is a trigger:

- **Security advisory or known exploited vulnerability:** prioritize a focused fix, or mitigate and escalate when no fix exists.
- **End of life or deprecation:** plan the migration before the deadline; use an ADR for durable compatibility or architecture changes.
- **Feature or bug need:** evaluate reuse and the standard library first, then add the smallest dependency change.
- **Routine cadence:** follow a cadence only when the project defines one; do not invent a schedule.
- **Major or breaking upgrade:** make it a focused change with a migration plan, tests, and an ADR when architecture, security, or compatibility boundaries change.

Run a dependency audit when dependencies change. Use the project's configured audit command; when none is configured, use the package manager's own built-in audit command if it has one. Either way it must be read-only: an audit or outdated report, never a command that changes the manifest or lockfile. If neither exists, record that gap; do not install new tooling without approval.

## Supply chain and CI

- Review before installing: check a new or upgraded package's exact name, provenance, and install or build scripts before the first install, and install with lifecycle scripts disabled where the package manager supports it. An install runs the package's code with your environment and credentials.
- Review new or upgraded packages for provenance, maintainer activity, install/build scripts, transitive dependencies, license, known vulnerabilities, and typosquatting.
- Do not run untrusted install or build scripts in an environment with secrets or broad credentials; keep secrets out of build logs and artifacts.
- Keep CI least-privileged: pin actions to immutable references, avoid exposing secrets to untrusted pull-request code, and protect publishing and release credentials.
- Treat unexpected credential access, publish-time behavior, or a compromised upstream package as a security finding and apply the STOP protocol in `docs/DEVELOPMENT_PROCESS.md`.

## Change workflow

- **Research and plan:** record why each dependency is added, removed, or upgraded; compare reuse and no-dependency options; flag foundational dependency decisions for an ADR.
- **Implementation:** review a new package before installing it (see Supply chain and CI), make the smallest complete change, update manifest and lockfile together, and update documentation or changelog when behavior, configuration, or operations change.
- **Review:** the `security-check` skill checks the diff and supply chain; the `quality-review` skill verifies dependency and version claims independently.
- **Escalation:** a considerable security or supply-chain risk stops the work; follow the STOP protocol in `docs/DEVELOPMENT_PROCESS.md`.

## Project configuration

Record project-specific facts here when needed; `Not configured` is a valid value:

- Package manager and lockfile: Not configured
- Read-only audit command: Not configured (the package manager's built-in audit is used when it has one)
- Update cadence and owner: Not configured
- Approval or exception requirements: Not configured
