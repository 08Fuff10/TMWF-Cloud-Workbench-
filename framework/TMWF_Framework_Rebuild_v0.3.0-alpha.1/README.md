# TMWF Framework

TMWF is a modular Arma Reforger runtime framework plus a prompt-driven scenario authoring layer. Its primary end goal is simple: describe a scenario in English, convert it into a validated engine-neutral specification, resolve only verified Reforger assets and map points, and hand the resulting plan to Workbench/runtime adapters.

## Target

- Arma Reforger stable target: **1.9.0.42**
- Framework version: **0.3.0-alpha.1**
- Framework API: **2**
- ScenarioSpec: **1**
- Scenario Plan: **1**
- Creator tag: **TMWF_**
- Project GUID: **C4BC27F3F44E3E43**
- Core dependency policy: **Arma Reforger only**
- Engine validation: **not yet completed**

## Primary workflow

`English prompt -> ScenarioSpec -> validator -> verified asset/map catalogs -> TMWF plan -> Workbench/runtime adapters -> engine acceptance -> playable scenario`

Example prompt:

> Create a 6-player co-op mission on Everon at night. US troops start from a FOB. First destroy an enemy radio station, then rescue a prisoner. After the rescue, launch a Soviet counterattack with two infantry groups and two vehicles. Difficulty hard, low ammunition, no respawns, medic required, and randomize enemy positions.

The repository can turn this into a ScenarioSpec and deterministic build plan today. It deliberately refuses to invent missing prefab ResourceNames or map coordinates.

## Architecture

`Prompt Authoring -> ScenarioSpec -> Resolver/Planner -> Workbench + Runtime Adapters`

`Core -> Services -> Gameplay Modules -> Content Packs -> Maps / Scenarios`

The runtime Core remains independent of a specific era, map, faction, weapon pack, vehicle pack, medical mod or third-party framework.

## Implemented source layers

The runtime contains lifecycle, config, typed events, server-authoritative networking, player sessions, GameMode bridge, factions, squads/roles, loadouts, spawn, objectives, territory, economy, construction, vehicles, AI/director, medical abstraction, progression, persistence primitives, admin/permissions, anti-grief, maps, content packs, UI, diagnostics and security.

The prompt-authoring layer adds:

- ScenarioSpec v1 JSON Schema
- English prompt compiler contract and offline heuristic compiler
- raid/sabotage/rescue/defend/convoy/patrol templates
- ScenarioSpec validation and objective-cycle detection
- asset and map resolution against verified catalogs
- deterministic `TMWF_PLAN|1` generation
- natural-language/structured regeneration patches
- Scenario Framework adapter manifest generation
- Workbench plan importer with dry-run safety
- Workbench map-point capture
- Resource Manager asset-candidate export
- catalog import/merge tools
- authoring tests and example build outputs

## Build an example

```bash
python tools/TMWF_ScenarioAuthor.py build \
  --prompt-file Authoring/examples/prompts/night_raid.txt \
  --asset-catalog Authoring/catalogs/TMWF_AssetCatalog.template.json \
  --map-catalog Authoring/maps/TMWF_MapCatalog.template.json \
  --out-dir Authoring/examples/build
```

The template catalogs intentionally leave engine resources unresolved. Populate verified catalogs through the Workbench plugins before expecting entity placement.

## Validation

```bash
python tools/TMWF_RunTests.py
```

Static validation is not an Arma Reforger Workbench compile. All engine-facing gates remain listed in `docs/ACCEPTANCE.md`.

## Documentation

Start with:

- `docs/PROMPT_SCENARIO_BUILDER.md`
- `docs/SCENARIO_SPEC.md`
- `docs/ASSET_CATALOG.md`
- `docs/SCENARIO_RUNTIME.md`
- `docs/WORKBENCH_IMPORTER.md`
- `docs/ARCHITECTURE.md`
- `docs/API.md`
- `docs/ACCEPTANCE.md`
- `docs/ROADMAP.md`
