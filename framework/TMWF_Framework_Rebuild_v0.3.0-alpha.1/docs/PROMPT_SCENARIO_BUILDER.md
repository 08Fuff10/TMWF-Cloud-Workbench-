# TMWF Prompt Scenario Builder

## Goal

The primary authoring goal of TMWF is to let a scenario designer describe a mission in ordinary English and convert that description into a validated, reproducible scenario definition without manually writing Enforce Script.

The pipeline is:

`English prompt -> ScenarioSpec -> validation -> asset/map resolution -> TMWF plan -> Workbench/runtime adapters -> engine validation -> playable scenario`

The prompt layer is deliberately separated from the runtime framework. A language model may decide *what* the scenario should contain, but it is never allowed to invent Reforger ResourceNames, Workshop IDs or map coordinates.

## Mobile-first workflow

1. Describe the scenario in ChatGPT from a phone or another client.
2. Produce or update a `TMWF ScenarioSpec` in English.
3. Run the authoring builder against verified catalogs.
4. Copy the resulting `.tmwfplan` to `$profile:TMWF/Scenarios/current.tmwfplan` on the Reforger host, or import it through the Workbench plugin.
5. Run the engine acceptance checks before treating the scenario as playable.

No OpenAI API key is required by the repository. ChatGPT can act as the external prompt author, while the repository also includes a deterministic offline heuristic compiler for supported English prompt patterns.

## CLI examples

Create a spec:

```bash
python tools/TMWF_ScenarioAuthor.py create \
  --prompt-file Authoring/examples/prompts/night_raid.txt \
  --out build/night_raid.scenario.json
```

Build a complete authoring bundle:

```bash
python tools/TMWF_ScenarioAuthor.py build \
  --prompt-file Authoring/examples/prompts/night_raid.txt \
  --asset-catalog Authoring/catalogs/TMWF_AssetCatalog.template.json \
  --map-catalog Authoring/maps/TMWF_MapCatalog.template.json \
  --out-dir build/night_raid
```

Regenerate a scenario:

```bash
python tools/TMWF_ScenarioAuthor.py patch \
  build/night_raid/rescue_mission.scenario.json \
  --instruction "Make the mission harder, disable respawn, and double patrol groups." \
  --out build/night_raid/rescue_mission.v2.scenario.json
```

## Safety contract

The authoring system must:

- keep stable symbolic IDs for objectives, assets and map points;
- reject broken objective dependency graphs;
- leave unknown assets unresolved instead of fabricating resource paths;
- leave unknown positions unresolved instead of fabricating coordinates;
- emit deterministic plans from the same spec/catalog inputs;
- keep engine-dependent work behind explicit Workbench acceptance gates.

This means a generated scenario can be structurally valid while still being intentionally incomplete until its asset and map catalogs have been populated in Workbench.
