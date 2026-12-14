# Hermes Agent integration (experimental)

Hermes is an optional advisory component, not a dependency of the vanilla TMWF Framework. It consumes the existing cloud_compile.py JSON report; it never replaces original Enfusion Workbench validation.

## Workflow

1. Run cloud_compile.py on an authorized Windows Workbench host or use an existing sanitized report.
2. On any Python 3.10+ host, generate a review prompt offline:
   `python hermes_review.py runs/<run-id>/report.json`
3. Inspect the prompt. By default only status, exit code, timeout and error count are included. For useful diagnostics, review/redact the report first and add `--include-errors`. Logs can contain secrets, usernames or proprietary paths; no automated redaction is claimed.
4. Optionally install Hermes from the official upstream instructions and create a dedicated profile with no GitHub credentials, plugins, MCP servers, messaging integrations, paid fallback models or unrestricted host access. Pin and review a supported release; verify `hermes chat --help` and tool availability. Use a disposable OS account/container, no repository write access and no mounted secrets. A profile and toolset selection are not a security sandbox.
5. After selecting and approving a provider/model and its costs, run:
   `python hermes_review.py runs/<run-id>/report.json --execute --profile tmwf --provider YOUR_PROVIDER --model YOUR_MODEL`
   The adapter invokes the documented one-shot CLI with stdin, a minimal todo toolset, no_mcp, rules ignored, three tool iterations and a timeout. No execution is enabled by default. Hermes itself may make multiple provider requests or retain sessions; limits are not a billing guarantee. Disable fallback providers in the profile and check provider-side budget limits.
6. Review the returned text manually. It is an untrusted proposal, never a patch or proof of compilation. Apply only reviewed changes on an isolated branch; rerun the original validator and negative control before merging.

## Boundaries and status

- No cloud resource, recurring task, GitHub token, API key, paid inference, or upstream installation is created by this integration.
- No automatic patch application, command execution by the adapter beyond launching Hermes, merge, or publishing.
- Python unit tests use mocked subprocesses; live Hermes, its version compatibility and native Enfusion compilation remain unverified until a suitable host and approved model are available.
- Next phase: bounded isolated patch proposals, asset resolution, and Workbench/MCP integration only after independent runtime validation. Preserve the vanilla-only framework core.

## Upstream references

- https://github.com/NousResearch/hermes-agent
- https://hermesagent.com/docs/reference/cli-commands
- https://hermesagent.com/docs/reference/toolsets-reference

## Scenario authoring bridge

The existing v0.3.0-alpha.1 ScenarioSpec schema and system contract are reused without modifying the framework release. The bridge supports:

- Offline prompt preparation: `python hermes_scenario.py prepare request.txt > scenario-prompt.txt`.
- Offline acceptance of a manually or externally generated JSON candidate: `python hermes_scenario.py accept candidate.json --out reviewed.scenario.json`.
- Explicit live generation on an isolated Hermes host: `python hermes_scenario.py generate request.txt --out reviewed.scenario.json --profile tmwf --provider YOUR_PROVIDER --model YOUR_MODEL`. This may incur provider charges and is not enabled by CI.

Candidate acceptance checks JSON syntax, duplicate keys, version, basic required objects, symbolic asset/map references, and rejects direct coordinates and known direct engine identifier fields. It calls the framework's existing semantic validator (including objective dependency checks). Before semantic validation, the bridge now applies the bundled Draft 2020-12 schema using jsonschema==4.26.0 (MIT). Install with `python -m pip install -r requirements-hermes.txt` before acceptance or live generation. The framework core remains dependency-free. The direct dependency is pinned; transitive dependencies are not locked. Schema acceptance is not proof of asset provenance or a Workbench compile. Unknown symbolic assets must still be resolved against reviewed catalogs. No existing scenario is overwritten.

Use the existing TMWF_ScenarioAuthor.py plan command with reviewed asset and map catalogs and --strict before considering deployment. Review all unresolved warnings and perform native Workbench acceptance tests. No generated candidate is automatically deployed.

The GitHub Actions offline-validation workflow runs on relevant changes, uses a read-only token, and does not call Hermes, install a provider, or launch Workbench. It runs the bridge tests and existing framework test suite.
