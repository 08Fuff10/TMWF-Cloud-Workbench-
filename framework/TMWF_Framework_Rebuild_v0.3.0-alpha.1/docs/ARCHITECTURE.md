# Architecture

## Design rules

1. The Core depends only on Arma Reforger.
2. Every public framework type uses the `TMWF_` creator tag.
3. Gameplay state mutations are server-authoritative when replication is active.
4. Content-specific entity creation belongs in content/scenario adapters, not the Core.
5. Services are registered in a deterministic order and shut down in reverse initialization order.
6. Events are typed and lazily allocated.
7. Config, API, network protocol and save schema versions are independent.
8. No `modded class` is allowed in the clean baseline unless an integration later proves it is unavoidable.

## Layers

- **Core**: lifecycle, registries, versioning, logging, runtime context.
- **Infrastructure**: config, events, networking, security, diagnostics, sessions, persistence.
- **Gameplay services**: factions, roles, squads, loadouts, spawn, objectives, territory, economy, construction, vehicles, AI, director, medical, progression, admin and anti-grief.
- **Content packs**: optional definitions/adapters for eras, factions, equipment and vehicles.
- **Map/scenario adapters**: locations, objectives, bases, spawn topology and scenario-specific engine bindings.

## Server authority

The Core treats clients as requesters, never as the source of truth for XP, ranks, permissions, resources, faction assignments or anti-grief decisions. Client-to-authority RPC identity is derived from replication ownership rather than accepted from client payloads.

## Prompt authoring boundary

Version 0.3 adds a separate authoring pipeline above the runtime framework:

`Prompt -> ScenarioSpec -> Validator -> Catalog Resolver -> Planner -> Workbench/Runtime Adapter`

This boundary is intentional. The language-model/compiler stage never owns engine ResourceNames, Workshop IDs or map coordinates. Those values must come from verified catalogs populated from Workbench or manually curated trusted data.

ScenarioSpec JSON is the source of truth. `.tmwfplan`, Scenario Framework adapter manifests and generated editor entities are build products. Regeneration edits the spec and rebuilds outputs instead of relying on hand-edited generated state.
