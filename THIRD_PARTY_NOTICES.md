# Third-party references and licensing inventory

Initial inventory, 2026-12-14. Not a complete software bill of materials, copyright clearance or substitute for upstream license texts. The following entries are references or optional external dependencies; inclusion here does not assert that their code is bundled, independently original or cleared for redistribution.

| Source | Scope / status | Upstream license evidence |
| --- | --- | --- |
| EnfusionMCP | Protocol reference in PR #5, pinned 282393978cbe00c143f0872cf334c8432741c8e4 | [MIT, pinned LICENSE](https://github.com/EnfusionMCP/EnfusionMCP/blob/282393978cbe00c143f0872cf334c8432741c8e4/LICENSE); 2025 enfusion-mcp contributors |
| Goldwep/enfusion-workbench-mcp | Optional external MCP adapter, reference in PR #5, pinned 93f527329d73ade29a414bd6484d4944a2c676b6 | [MIT, pinned LICENSE](https://github.com/Goldwep/enfusion-workbench-mcp/blob/93f527329d73ade29a414bd6484d4944a2c676b6/LICENSE); 2025 enfusion-mcp contributors, 2026 Goldwep; upstream lineage stated in license |
| fma-rc/enfusion-mcp | Linux reference in PR #1, pinned 1225442b09d20c49fc9ab6f5d2e2b1d8e7c9668c | [MIT, pinned LICENSE](https://github.com/fma-rc/enfusion-mcp/blob/1225442b09d20c49fc9ab6f5d2e2b1d8e7c9668c/LICENSE) |
| NousResearch/hermes-agent | Optional external integration in PR #3/#6; exact deployed version not yet pinned | [MIT root LICENSE](https://github.com/NousResearch/hermes-agent/blob/main/LICENSE); component-specific licenses may differ |
| jsonschema 4.26.0 | Optional Python dependency in PR #6; PyPI confirms MIT and publishing commit a7277432b0f7bcd0551f6e589d30457017125df4 (2026-01-07); packaged license text and resolved transitive dependencies still to verify | [PyPI release](https://pypi.org/project/jsonschema/4.26.0/) |
| Bohemia Interactive Arma Reforger / Enfusion | Proprietary game, tools, stock assets, documentation; use locally under applicable terms, not relicensed here | [Stable Tools EULA](https://store.steampowered.com/eula/1874910_eula_1), [Experimental Tools EULA](https://store.steampowered.com/eula/1890880_eula_0), [game EULA](https://reforger.armaplatform.com/eula) |
| RHS Status Quo | Intended optional scenario dependency in PR #4; exact version, terms and assets not yet verified | No redistribution permission asserted; verify actual Workshop listing and terms |
| Steam / Proton, Python, Node.js, CI actions and transitive libraries | External runtime/build dependencies where applicable | Verify exact versions, terms and any bundled license obligations before distribution |

## Optional Hermes wheel provenance (20 December 2026)

[PyPI's publishing attestations](https://pypi.org/project/rpds-py/0.30.0/#files) associate the two inspected `rpds-py` 0.30.0 CPython 3.10 x86-64 wheels with upstream commit `c38c9795cc6a1b4d95bd1863e7164f889a638adf` and [publishing run 19804221287](https://github.com/crate-py/rpds/actions/runs/19804221287/attempts/1). An earlier inspection independently matched both archive digests against PyPI and found the package LICENSE member in each, without installing them.

| Artifact target | SHA-256 |
| --- | --- |
| CPython 3.10 x86-64 manylinux 2.17/2014 | `0c0e95f6819a19965ff420f65578bacb0b00f251fefe2c8b23347c37174271f3` |
| CPython 3.10 Windows AMD64 | `1726859cd0de969f88dc8673bdd954185b9104e05806be64bcd87badbe313169` |

The pinned [Cargo manifest](https://github.com/crate-py/rpds/blob/c38c9795cc6a1b4d95bd1863e7164f889a638adf/Cargo.toml) and [lockfile](https://github.com/crate-py/rpds/blob/c38c9795cc6a1b4d95bd1863e7164f889a638adf/Cargo.lock) are source inventory, not a per-wheel bill of materials. Selected source entries: [rpds 1.2.0](https://docs.rs/crate/rpds/1.2.0/source/Cargo.toml) (MIT), [archery 1.2.2](https://github.com/orium/archery/blob/v1.2.2/Cargo.toml) (MIT), [PyO3 0.27.2](https://docs.rs/crate/pyo3/0.27.2/source/Cargo.toml) and [triomphe 0.1.15](https://docs.rs/crate/triomphe/0.1.15/source/Cargo.toml) (both MIT OR Apache-2.0). The [publishing workflow](https://github.com/crate-py/rpds/blob/c38c9795cc6a1b4d95bd1863e7164f889a638adf/.github/workflows/CI.yml) does not explicitly pass `--locked` in the relevant maturin arguments. Actual target-specific inclusion, license choices and required notices remain open. Keep optional upstream installation separate from bundling. This evidence does not clear the separate root release ZIP for redistribution.

If third-party code is actually copied or packaged, include its full required notices and license text alongside it, document file-level origin and modifications, and resolve compatibility before merge. Links alone are not sufficient for redistributed MIT code. Do not import proprietary content merely because an upstream repository labels its own code MIT. Maintain a complete dependency and asset inventory before release.
