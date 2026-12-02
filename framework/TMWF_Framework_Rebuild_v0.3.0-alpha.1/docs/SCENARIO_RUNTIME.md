# TMWF Scenario Runtime

The runtime consumes a line-oriented `TMWF_PLAN` file after the prompt and catalog stages have completed.

## Why a line-oriented plan

The plan is deliberately simple to parse in Enforce Script and easy to inspect in logs. JSON remains the authoring source of truth; the plan is a deterministic engine-facing build product.

Header:

```text
TMWF_PLAN|1
```

Important directives include:

- `SCENARIO`
- `MAP`
- `MAPPOINT`
- `RULE`
- `FACTION`
- `ROLE`
- `OBJECTIVE`
- `REQUIRES`
- `OBJECTIVE_LOCATION`
- `AIPROFILE`
- `DIRECTOR`
- `ENTITY`
- `UNRESOLVED_ASSET`
- `ENCOUNTER`
- `VICTORY`

`TMWF_ScenarioRuntimeService` currently applies logical framework directives on server authority. Entity deployment, Scenario Framework object creation and content-specific spawning remain adapter responsibilities.

## Configuration

Prompt scenarios are controlled by:

- `m_bEnablePromptScenarios`
- `m_bAutoLoadPromptScenario`
- `m_sPromptScenarioPlanPath`
- `m_bStrictScenarioPlan`
- `m_bSpawnResolvedPromptEntities`

Automatic loading and runtime ENTITY spawning both default to off. This prevents a broken generated plan or an incorrectly cataloged prefab from silently affecting every scenario before the first Workbench/runtime validation has been completed.

When runtime ENTITY spawning is explicitly enabled, `TMWF_ScenarioEntitySpawner` loads only the ResourceName already present in the resolved plan and spawns it on server authority. It does not discover or guess resources.

## Current engine boundary

The source implementation is not proof of engine compatibility. Workbench compilation, dedicated-server plan loading and every content adapter must pass `docs/ACCEPTANCE.md` before the generated scenario is treated as playable.
