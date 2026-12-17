# Enfusion integration review — 2026-12-13

## Decision

Preserve the vanilla-only TMWF framework and the existing ScenarioSpec pipeline. Prefer an optional Goldwep MCP adapter for editor authoring and a small independent native NET API probe for validation. Do not decompile or patch proprietary binaries. This is a source review, not a native acceptance test.

| Candidate | Reviewed source revision | Finding |
|---|---|---|
| EnfusionMCP | 282393978cbe00c143f0872cf334c8432741c8e4 | Package 0.6.1; MIT; useful protocol reference, not the preferred provider |
| Goldwep/enfusion-workbench-mcp | 93f527329d73ade29a414bd6484d4944a2c676b6 | Package 2.0.0-rc.2; MIT LICENSE; preferred candidate pending dependency, security and host acceptance review |

Both projects use a local MCP process and a native Workbench connection. Counts of tools, indexed classes and tests are upstream claims, not independently executed acceptance tests. Goldwep's current wb_validate_scripts is an alias of wb_scripts validate against the OPEN project, not the former headless build operation. It accepts PC and WORKBENCH, not arbitrary configuration names. Do not pass an unrelated project path or assume a successful verdict belongs to the intended addon.

The older EnfusionMCP implementation has mismatched game/play mode labels, SaveAs fallback to Save, application-level errors that can be rendered as success, forced restart on missing handlers, and caller-supplied project roots. Do not import its editor control or unrestricted write tools unchanged.

## Independent probe

workbench_net.py uses only the documented IsWorkbenchRunning and ValidateScripts operations over fixed loopback 127.0.0.1:5775, with bounded frames, timeouts and strict success fields. No handler installation, arbitrary API dispatch, automatic process launch, network listener or third-party dependency is introduced. Dry-run is default. Native validation may compile/reload scripts in the active Workbench; use only a disposable authorized test project.

    python workbench_net.py status
    python workbench_net.py validate --config PC
    python workbench_net.py status --execute
    python workbench_net.py validate --config WORKBENCH --execute

The probe emits counts only, not diagnostics text, to avoid sending source paths or logs to an agent by default. It does NOT verify which project is loaded, run gameplay tests or authorize release. Missing/malformed results fail closed. Native response shape and the port must still be verified on the installed Workbench. Existing cloud_compile.py remains a separate experimental CLI path; upstream reports suggest CLI argument syntax and exit behavior can vary. Calibrate on a licensed host instead of assuming equivalence.

## Hermes boundary

PR #3 is a separate, optional advisory integration and remains draft. Its current no-MCP reviewer must not be silently promoted to an unrestricted editor agent. A future dedicated local profile can discover approved Goldwep stdio tools after operator approval. Start with offline API lookup only, then add reviewed operations individually. Hermes tools.include filters discovery, not OS permissions. Pin the exact source revision and lockfile, inspect dependency and install scripts, and run in a dedicated account/isolated checkout with no credentials or unrelated files. No public NET API port. Do not expose shell, arbitrary menu execution, unrestricted project roots, deployment, publish or forced restart to the agent.

## Required acceptance

1. Confirm matching licensed game, tools, addon dependencies, and authorized Windows host.
2. Confirm active project identity and version independently; do not rely on the probe for identity.
3. Validate a known-good vanilla/addon project; introduce a deliberate syntax error in a disposable copy and verify failure; revert and verify success.
4. Compare native structured verdict and original compiler logs for the same project and configuration.
5. Verify Goldwep tools/list and Hermes filtering in an isolated profile, with explicit provider and cost approval.
6. Import a strict, resolved TMWF scenario plan, check actual saved files and resource GUIDs; run objective, spawn, AI and multiplayer smoke tests.
7. Keep repair attempts bounded, review diffs, remove temporary dev handlers and verify packaging. Do not auto-publish.

No host, paid inference, native execution or deployment is enabled by this change. Runtime tests and remote ChatGPT gateway remain future work.

## Sources

- https://community.bistudio.com/wikidata/external-data/arma-reforger/EnfusionScriptAPIPublic/Page_NetApi.html
- https://community.bistudio.com/wiki/Arma_Reforger:Startup_Parameters
- https://community.bistudio.com/wiki/Arma_Reforger:Workbench_Plugin
- https://github.com/EnfusionMCP/EnfusionMCP/tree/282393978cbe00c143f0872cf334c8432741c8e4
- https://github.com/Goldwep/enfusion-workbench-mcp/tree/93f527329d73ade29a414bd6484d4944a2c676b6
- https://github.com/Goldwep/enfusion-workbench-mcp/blob/93f527329d73ade29a414bd6484d4944a2c676b6/src/tools/wb-validate-scripts.ts
- https://github.com/NousResearch/hermes-agent/blob/main/website/docs/reference/mcp-config-reference.md
