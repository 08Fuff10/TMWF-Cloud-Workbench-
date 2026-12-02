# TMWF implementation order

## Runtime foundation

1. [x] Project skeleton and creator tag
2. [x] Versioning and logging
3. [x] Service/module lifecycle and dependency validation
4. [x] Bootstrap component
5. [x] Configuration
6. [x] Typed event system
7. [x] Networking/RPC transport foundation
8. [x] Player sessions and reconnect model
9. [x] GameMode bridge
10. [x] Faction abstraction
11. [x] Squads and roles
12. [x] Loadout policy
13. [x] Spawn/respawn policy
14. [x] Objectives
15. [x] Territory/bases abstraction
16. [x] Supply/economy
17. [x] Construction abstraction
18. [x] Vehicle abstraction
19. [x] AI budget/profile layer
20. [x] AI Director
21. [x] Medical abstraction
22. [x] Score/rank/progression
23. [x] Persistence state abstraction
24. [x] Admin/permissions
25. [x] Anti-grief
26. [x] Map abstraction
27. [x] Content-pack registry
28. [x] UI/localization contract
29. [x] Debug/diagnostics/security
30. [x] Static tests, packaging and migration tooling

## Prompt scenario authoring

31. [x] ScenarioSpec v1 schema
32. [x] English prompt-authoring contract
33. [x] Offline English heuristic compiler
34. [x] Scenario templates
35. [x] Objective graph validation
36. [x] Verified asset resolver
37. [x] Verified map-point resolver
38. [x] Deterministic plan generation
39. [x] Scenario regeneration/patching
40. [x] Scenario Framework adapter manifest
41. [x] Scenario runtime plan parser/service
42. [x] Workbench plan importer source
43. [x] Workbench map-point capture source
44. [x] Resource Manager asset-candidate export source
45. [x] Catalog import/merge tools
46. [x] Mobile-first authoring documentation
47. [x] Authoring unit tests and example build

## Engine acceptance gates

48. [ ] Workbench game-script compile
49. [ ] Workbench plugin-script compile
50. [ ] Scenario plan importer dry-run in World Editor
51. [ ] Asset-candidate export using real Resource Manager selection
52. [ ] Map-point capture in a real world
53. [ ] Verified catalog rebuild and resolved example plan
54. [ ] Resolved ENTITY creation/undo in World Editor
55. [ ] Scenario Framework host-world hierarchy/component integration
56. [ ] Dedicated-server prompt-plan auto-load
57. [ ] Gameplay objective/encounter adapter integration
58. [ ] Resource/prefab/config validation
59. [ ] Dedicated-server RPC/reconnect tests
60. [ ] Live loadout/spawn integration
61. [ ] Persistence database/save/load/migration tests
62. [ ] Runtime localization build/registration
63. [ ] AI/navmesh integration tests
64. [ ] Performance/load test
65. [ ] PS5/Xbox/PC crossplay
66. [ ] Stable Workshop release gate

The source-side authoring architecture is implemented. A generated plan is not considered playable until the applicable engine gates above have passed in the actual Arma Reforger toolchain.
