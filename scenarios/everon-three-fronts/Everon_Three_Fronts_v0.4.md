# Everon: Three Fronts v0.4 — Complete authoring specification

**Status: offline specification only. No engine build or playable release yet.**

This revision extends [v0.3](Everon_Three_Fronts_v0.3.md) and its vehicle profiles without replacing its seven published map anchors, six-player faction caps, 45-minute round, 20-second respawn, four neutral sectors, support-only XP, bilateral coalitions, accelerated building or backpack relief.

The authoritative data for this revision is [v0.4 authoring JSON](Everon_Three_Fronts_v0.4.authoring.json). The original JSON and its marker diagram remain available. Exact resource GUIDs, asset bindings, final transforms and engine version are intentionally unresolved.

## Checklist coverage

| Domain | Specification / acceptance |
|---|---|
| World | Stock Everon, provisional 09:00 clear-weather baseline; verify world, mission header and subscene resources. |
| Factions | EDF, US, RU; mutual hostility at start, six slots per team, server-controlled bilateral relations. |
| Infrastructure | Three protected HQs with barracks, fixed-kit arsenal, aid station, command terminal, motor pool and service bay; four neutral objectives. |
| Spawn | HQ-only unlimited respawn, 20 s delay, 10 s protection, verified alternate spawn if blocked; late join and reconnect. |
| Inventory | Six role slots per faction, fixed RHS kits, medic and engineer tools; no costs or rank locks, prevent kit duplication. |
| Vehicles | Two utility vehicles, one IFV and one MBT per team; identical verified assets across factions, staged profiles and cleanup. |
| AI | Off by default; optional four guards per faction, two groups of two; navmesh and coalition hostility verification required. |
| Capture | 45 s eligible uncontested occupation; one point per owned sector per 30 s; highest score after 45 minutes wins, ties draw. |
| Construction | 2x progress, two slots per sector, verified ground or walkable roof anchors; no floating or obstructive objects. |
| Logistics | All supply, costs, deliveries and relay gates off; repairs, refuelling, rearming, spawn and construction remain available. |
| Medical | Vanilla medical baseline, aid station and player treatment, no ACE dependency or station/self-heal XP. |
| Progression | +10 healing, shared +10 build pool, +25 capture after 20 eligible seconds; no kill XP or perks; anti-farming. |
| Communication | Local voice, faction/group radio, seven public HQ/sector markers; private service markers, no live troop tracking. |
| Tasks | Capture and defend four objectives; ownership, contest, vote, expiry and result notifications; no random side tasks in baseline. |
| Rules | Provisional first-person baseline, friendly fire retained, no automatic bans, no new aircraft, artillery or persistent campaign. |
| UI | English, controller-first briefing, faction/role selection, spawn, score, ballot and rank screens; text plus color. |
| Admin | Dedicated server roles, diagnostics, kick/ban and reset; score-altering actions logged. |
| Network | Server authority, request validation, replay protection, replicated state and late-join snapshot. |
| Persistence | Round-only state, reconnect restoration, no saved campaign; deterministic round reset. |
| Performance | 18 players, 12 active vehicles, optional 12 guards, eight build objects; protected cleanup and full-round load test. |
| Dependencies | Stable RHS Status Quo, exact version and transitive dependencies to resolve in Workbench; no fabricated resource IDs. |
| Technical | Explicitly engine-neutral authoring; three-faction mode needs dedicated adapters before engine generation. |
| Quality | Offline contract tests plus mandatory engine compile, multiplayer, controller, vehicle and performance gates. |

## Baseline and optional profiles

- **Infantry:** transport-only after verification; AI off.
- **Armor (intended full scenario):** utility, IFV and MBT classes enabled only with verified bindings for all three teams. Missing assets must disable the affected class globally and block full armor release.
- **HQ guards:** optional test overlay, four guards per faction. Do not enable until navmesh and coalition hostility changes are verified.

## Newly selected provisional defaults

09:00, clear static weather, first-person camera, own-squad names if supported, 30-second round restart, no campaign persistence and no new optional gameplay dependencies. Existing capture semantics are clarified: contested sectors keep scoring for the current owner until a successful ownership change; leaving the zone or changing the claimant resets progress. These are authoring decisions, not verified engine behaviour.

The previous AI composition array described four members per group despite specifying four guards in two groups. v0.4 reconciles the inconsistency with two guards per group and twelve total optional guards. The existing vehicle profile test gates remain unchanged.

## Release gate

1. Resolve exact stable game build, RHS resources and faction keys.
2. Bind all seven anchors to valid world transforms, accessible facilities and spawn locations. Validate road timing and tracked-vehicle access.
3. Implement and verify the missing scenario-specific adapters. ScenarioSpec v1 has a single primary player-faction field and does not by itself prove support for multi-team scoring or bilateral alliances. Never silently flatten this scenario to two teams.
4. Compile, load and run three-client capture/score tests, six-client coalition and XP tests, then full 18-player dedicated-server sessions. Verify infantry and armor separately, optional AI separately, then PS5/Xbox controller and crossplay behaviour.
5. Confirm supply independence, build and backpack behaviour, ownership and marker replication, no duplicate votes or XP, round cleanup and reset. Only then mark the scenario playable.

Offline tests: `python -m unittest -v test_everon_three_fronts_v04` from the repository root. These tests check the declared data contract; they do not execute Enfusion scripts or validate prefabs. The existing repository workflow discovers the root test file.

Sources: [Bohemia sample base layer](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/blob/main/SampleMod_NewFaction/Worlds/MP/CTI_Campaign_Eden_base_Layers/bases.layer), [Scenario Framework](https://community.bistudio.com/wiki/Arma_Reforger:Scenario_Framework), [Script API](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/), [RHS Status Quo](https://reforger.armaplatform.com/workshop/595F2BF2F44836FB/changelog).
