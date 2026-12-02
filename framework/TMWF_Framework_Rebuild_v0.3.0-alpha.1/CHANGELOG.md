# Changelog

## 0.3.0-alpha.1 - 2026-12-02

Prompt-scenario authoring milestone.

Added:
- ScenarioSpec v1 JSON Schema and English authoring contract
- English prompt compiler plus raid, sabotage, rescue, defend, convoy and patrol templates
- ScenarioSpec validator with dependency/cycle checks
- verified asset and map catalog resolvers
- deterministic `TMWF_PLAN|1` planner
- natural-language and structured regeneration patches
- Scenario Framework adapter manifest and documented class-intent mappings
- Scenario runtime plan parser/service and config-controlled plan loading
- optional authority-only runtime prefab spawning for verified `ENTITY` directives (disabled by default)
- Workbench scenario plan importer with dry-run and unresolved-asset safety gates
- Workbench map-point capture plugin
- Resource Manager verified asset-candidate exporter
- catalog import/merge commands
- mobile-first authoring documentation and authoring test suite

Changed:
- Framework version raised to 0.3.0-alpha.1.
- Config container raised to version 3.
- Added ScenarioSpec and Scenario Plan version constants.
- Primary project goal is now prompt-driven scenario creation.

Deliberately unresolved:
- no fabricated Reforger ResourceNames, Workshop IDs or coordinates
- automatic creation of a complete Bohemia Scenario Framework hierarchy remains a Workbench engine gate
- Workbench compile, dedicated runtime loading, entity placement and crossplay remain unvalidated

## 0.2.0-alpha.1 - 2026-12-02

Major static-completion milestone for the clean runtime rebuild. Added the modular gameplay, persistence, admin, anti-grief, map/content, diagnostics, security, Workbench helper and release-tooling layers.

## 0.1.0-alpha.4 - 2026-11-27

Added versioned config, typed events, RPC foundation, player sessions and GameMode bridge. Static validation passed; no engine compile claimed.
