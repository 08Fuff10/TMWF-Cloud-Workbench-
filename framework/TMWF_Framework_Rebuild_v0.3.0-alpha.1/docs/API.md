# TMWF public API overview

The stable integration surface is the `TMWF_FrameworkContext`. Consumers should obtain services from the context instead of reaching into service internals.

## Core service getters

- `GetEvents()`
- `GetConfigService()` / `GetConfig()`
- `GetNetworkService()`
- `GetPlayerSessionService()`
- `GetGameModeBridgeService()`
- `GetFactionService()`
- `GetRoleService()`
- `GetSquadService()`
- `GetLoadoutService()`
- `GetSpawnService()`
- `GetObjectiveService()`
- `GetTerritoryService()`
- `GetEconomyService()`
- `GetConstructionService()`
- `GetVehicleService()`
- `GetAIService()`
- `GetDirectorService()`
- `GetMedicalService()`
- `GetProgressionService()`
- `GetPersistenceService()`
- `GetAdminService()`
- `GetAntiGriefService()`
- `GetMapService()`
- `GetContentPackService()`
- `GetUIService()`
- `GetDiagnosticsService()`
- `GetSecurityService()`

## Integration guidance

Content packs should register definitions through the relevant service and keep direct engine spawning in their own adapter. Scenario code should refer to framework IDs, not hard-coded Workshop assets. External mods should subscribe to typed events rather than patching TMWF internals.

API compatibility is controlled by `TMWF_Version.API`. Content packs can declare a minimum API in `TMWF_ContentPackDefinition`.

## Prompt Scenario Authoring API (0.3 alpha)

The authoring layer is primarily a file/CLI contract rather than a runtime RPC API.

- `TMWF_ScenarioAuthor.py create`: prompt -> ScenarioSpec.
- `validate`: validate ScenarioSpec and objective dependencies.
- `plan`: resolve catalogs and generate `.tmwfplan`.
- `patch`: regenerate an existing ScenarioSpec.
- `build`: create spec, plan, Scenario Framework adapter manifest and report.
- `import-assets`: merge Workbench-exported ResourceNames into an asset catalog.
- `import-map-points`: merge Workbench-captured coordinates into a map catalog.

Runtime access is available through `TMWF_FrameworkContext.GetScenarioRuntimeService()`. The service loads only the deterministic plan contract; content spawning remains adapter-owned.
