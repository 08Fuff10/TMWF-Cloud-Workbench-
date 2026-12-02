# TMWF engine acceptance matrix: 0.3.0-alpha.1

No item below is considered passed by static Python validation alone.

## A. Compile and project

1. Open the addon in the current stable Arma Reforger Workbench.
2. Confirm Arma Reforger is the only Core project dependency.
3. Reload game scripts and require zero `SCRIPT (E)` errors from TMWF.
4. Reload Workbench scripts and require all TMWF plugins to compile.
5. Create/load a `TMWF_FrameworkConfig` and verify Config Version 3 fields/defaults.
6. Launch with the config field empty and verify built-in defaults.

## B. Prompt scenario authoring

7. Run `TMWF Import Scenario Plan` in dry-run mode against `Authoring/examples/specs/night_raid.tmwfplan`.
8. Confirm the dry run reports the two intentionally unresolved example assets and creates no entities.
9. Select a real Resource Manager prefab and run `TMWF Export Asset Candidates`.
10. Merge the exported TSV through `import-assets` and confirm the exact Workbench ResourceName is retained.
11. Select a real World Editor entity and run `TMWF Capture Map Point`.
12. Merge the captured TSV through `import-map-points` and confirm coordinates match the selected entity origin.
13. Rebuild the example with verified catalogs and require expected symbolic references to resolve.
14. Import a plan containing at least one resolved `ENTITY` directive with Dry Run disabled.
15. Confirm World Editor creates the entity at the expected transform and one Undo operation reverts the import action.
16. Verify unresolved assets still block non-dry-run import unless explicitly overridden.
17. Validate the generated `*.scenario_framework.json` against the real host-world Scenario Framework structure.
18. Implement/validate the host-world adapter that creates or configures Scenario Framework task/spawn objects.

## C. Runtime prompt-plan loading

19. Copy a validated plan to `$profile:TMWF/Scenarios/current.tmwfplan`.
20. Enable prompt scenarios but keep auto-load disabled; verify no automatic mutation occurs.
21. Enable auto-load and run a dedicated server; verify the server applies the logical plan once.
22. Verify clients do not independently apply authoritative scenario state.
23. Verify invalid plan versions fail cleanly.
24. With Strict Scenario Plan enabled, verify invalid plans fail framework startup as designed.
25. Validate objective prerequisites, faction/role registration, map points, AI profiles and director definitions created by the plan.
26. Implement/validate encounter, entity and victory adapters for pending deployment directives.

## D. Lifecycle and multiplayer transport

27. Verify deterministic startup/shutdown and no duplicate subscriptions after scenario restart.
28. Place `TMWF_PlayerNetworkComponent` in a player-owned replicated hierarchy with an `RplComponent`.
29. Dedicated server + one client: successful matching-protocol handshake.
30. Mismatched protocol: rejected handshake.
31. Spam requests: configured token-bucket limit holds without instability.
32. Proxy/non-owner cannot impersonate the owner RPC path.
33. Join-in-progress and reconnect rebuild sessions correctly.

## E. Gameplay services

34. Register/switch test factions on authority.
35. Create/join/leave squads and enforce role limits.
36. Verify loadout faction/role/rank policies.
37. Verify respawn cooldown/tickets.
38. Run objective completion/failure chains from a generated plan.
39. Change territory ownership and economy/supply state.
40. Create content-adapter construction/vehicle/AI entities and track/untrack them.
41. Verify AI budget enforcement and director cooldown/min-player checks.
42. Drive medical state changes through a Vanilla adapter and verify progression rewards.
43. Verify kill/death/teamkill progression and anti-grief scoring on authority only.

## F. Persistence/admin/security

44. Configure a real Reforger PersistenceSystem provider.
45. Save, restart the dedicated server, load and verify player/scenario state.
46. Test save-schema migration from an older fixture.
47. Verify admin role assignment by backend identity and permission checks.
48. Verify anti-grief exemptions/escalation.
49. Verify malformed/unauthorized client requests cannot mutate authoritative state.

## G. UI/localization/performance/release

50. Build TMWF StringTable/runtime tables and verify English plus one translated language.
51. Run a populated dedicated-server soak test with diagnostics enabled.
52. Profile server/client script cost and network traffic.
53. Verify construction/vehicle/AI soft limits under load.
54. Run PS5/Xbox/PC crossplay scenarios.
55. Run all static tests again from a clean checkout.
56. Package a release and verify its SHA-256 and ZIP integrity.
57. Only then promote the project from alpha toward beta/stable.
