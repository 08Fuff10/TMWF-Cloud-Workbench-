# TMWF ScenarioSpec v1

`ScenarioSpec` is the engine-neutral contract between natural-language authoring and the TMWF runtime/Workbench adapters.

The normative JSON Schema is `Authoring/schemas/TMWF_ScenarioSpec.schema.json`.

## Main sections

- `schemaVersion`: current value is `1`.
- `scenario`: stable ID, display title, map ID and template.
- `players`: min/max player count, player faction and respawn policy.
- `environment`: time and weather intent.
- `difficulty`: named preset and scaling values.
- `rules`: medical/logistics and other scenario-level policy.
- `objectives`: ordered task graph with explicit prerequisites.
- `encounters`: reinforcements, counterattacks and other director events.
- `locations`: symbolic map points or explicitly supplied coordinates.
- `content`: enemy faction and content-provider intent.
- `requestedCapabilities`: features the scenario expects from adapters.
- `authoring`: deterministic seed and authoring metadata.

## IDs and references

ScenarioSpec uses symbolic IDs. For example:

```json
{
  "target": {
    "asset": "objective.radio_station"
  },
  "location": {
    "mapPoint": "radio_site_alpha"
  }
}
```

Neither string is a Reforger ResourceName. Resolution happens later against catalogs that were populated from actual Workbench data.

## Objective graph

Every `requires` entry must reference an existing objective. Cycles are invalid. This makes generation and regeneration predictable and allows the runtime service to determine availability without guessing.

## Regeneration

Regeneration edits the ScenarioSpec, not generated Workbench entities directly. This preserves a single source of truth. Generated plans and scenes should be treated as build outputs unless a future reverse-import feature explicitly captures editor changes.
