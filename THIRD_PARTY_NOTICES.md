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

If third-party code is actually copied or packaged, include its full required notices and license text alongside it, document file-level origin and modifications, and resolve compatibility before merge. Links alone are not sufficient for redistributed MIT code. Do not import proprietary content merely because an upstream repository labels its own code MIT. Maintain a complete dependency and asset inventory before release.
