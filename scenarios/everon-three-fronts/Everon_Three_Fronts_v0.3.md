# Everon: Three Fronts v0.3
**Map layout and gameplay settings | Stock Everon | 18-player PvP | Workbench binding pending**

This revision retains **three protected headquarters and four neutral capture sectors** and adds faster construction, backpack movement relief, roof placement and map markers. The companion JSON records the selected anchors and settings; it is authoring data, not a TMWF ScenarioSpec or an installable mod.

## 1. Base layout

Coordinates below are rounded **X, Z world metres**, taken from [Bohemia's Everon sample base layer](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/blob/main/SampleMod_NewFaction/Worlds/MP/CTI_Campaign_Eden_base_Layers/bases.layer). They are reference anchors, not final spawn transforms. Field elevation, heading, building entrances, vehicle clearance and road travel times still need an in-engine check.

| HQ | Faction | Anchor X, Z | Placement rule |
|---|---|---:|---|
| Villeneuf | EDF | 2910, 6494 | Use the village edge, not the capture approach road. |
| Tyrone | US | 5007, 8921 | Use the landward edge; no airfield spawn or air support. |
| Chotain | RU | 6991, 6075 | Use a road-accessible pad outside the centre; verify tracked access. |

| Neutral sector | Radius | Anchor X, Z | From Villeneuf / Tyrone / Chotain |
|---|---:|---:|---|
| Montignac | 85 m | 5124, 6981 | 2.27 / 1.94 / 2.08 km |
| Gravette | 65 m | 4012, 7883 | 1.77 / 1.44 / 3.48 km |
| Entre-Deux | 65 m | 6015, 7178 | 3.18 / 2.01 / 1.47 km |
| Figari | 75 m | 5126, 5496 | 2.43 / 3.43 / 1.95 km |

**Why this layout:** Montignac is 1.94–2.27 km from all three HQs in straight-line distance. The other objectives make a rough ring: Gravette favours west/north access, Entre-Deux north/east, and Figari west/east. The [community Conflict Scenario Plus](https://reforger.armaplatform.com/workshop/6570BE5B3AB3E801-EveronConflictScenarioPlus) independently moved an objective from Saint-Philippe to Montignac. That supports the site selection, not the three-team balance claim. Airports and distant ends of the island stay outside the scoring layout for this 18-player test.

**Driving acceptance:** Time the same transport from all three HQ exits to the Montignac zone edge on usable roads, three clean runs per team. Target slowest median ≤120% of fastest. Test every team's two nearby side sectors and verify that a tank can exit each motor pool forward, with a second usable exit route. If a team fails, adjust the HQ within its locality first, then compare again. The table measures distance, not time.

## 2. Functional buildings

Place the following service points in or next to accessible structures. Use a freestanding shelter or pad if the selected vanilla building is locked, decorative, or lacks room for the interaction. All HQ functions check own-faction access on the server; a coalition does not grant HQ access.

| Facility | Where | Gameplay function |
|---|---|---|
| Respawn barracks | Every HQ | Own-team spawn, 20 s delay; 10 s protection, ends when firing. Keep spawn paths out of vehicle lanes. HQ cannot be captured or scored. |
| Arsenal | Every HQ | Fixed role kit and ammunition issue; reissue replaces the issued kit, with a 90 s cooldown. No supply stock, spending or rank locks. |
| Aid station | Every HQ | Own-team treatment and medical-kit refill. Station treatment itself earns no XP. |
| Command post | Every HQ | Team scoreboard, ballot state and expiry display. Players can vote from the faction UI, not only inside the building. Only the server can change relationships. |
| Motor pool | Every HQ | Assigned slots and replacement timers; no shopping menu, no supply cost, no duplicate spawn when occupied. Opponents cannot take vehicles out of its protected spawn area during the spawn window. |
| Service bay | Every HQ | Repair, refuel and rearm own stationary vehicles after 15 uninterrupted seconds. One vehicle at a time; stop service on movement; per-vehicle cooldown of 120 s. |
| Capture post and build area | Every neutral sector | Show ownership and capture progress. Two fixed build slots: sandbag cover and a sheltered medical position. Each slot may use an approved ground or roof anchor, not both. Both cost zero; the latter provides cover only. No forward spawn, arsenal, vehicle service or logistical functions. |
| Other buildings | Anywhere | Ordinary cover only; no capture, service or spawn outside the designated area. |

Economy, supply trucks, deliveries, costs, supply lines and radio-relay gates are disabled. Scripted cooldowns and construction-slot caps are not currencies.

## 3. Vehicles and troops

Use [stable RHS Status Quo, Workshop 595F2BF2F44836FB](https://reforger.armaplatform.com/workshop/595F2BF2F44836FB/changelog). Exact resource names, faction keys, paint support and entry/exit slots must come from the installed stable build. Suggested variants are not verified prefab references.

| Pool per faction | Active cap | Replacement delay after destruction | First-pass asset policy |
|---|---:|---:|---|
| Unarmed utility transport | 2 | 120 s | One shared RHS M1025-family utility variant, if verified |
| IFV | 1 | 240 s | One shared RHS Kurganets-25 variant, if verified |
| Main battle tank | 1 | 300 s | Armor profile only: one shared RHS T-90M-family variant, if verified |

The shared platforms are an intentional gameplay control, even on the US side. Mark vehicles with faction identifiers if supported; do not make a paint job or an unverified equivalent a dependency. An unresolved class is disabled **for all three**. Start with the infantry profile (transports only), then turn on the IFV and tank for the armor profile. No aircraft, artillery or extra dependency packs in v0.3.

- **Six player slots per faction:** four in the infantry squad (squad leader, medic, engineer, rifleman/driver); two in the vehicle crew (commander/gunner and driver). The rifleman can flex into a third vehicle seat if the selected prefab needs it. Role tools: medic kit, shovel for the engineer, standard modern RHS faction kits. Use M4A1-family kits for US and EDF with clearly different uniforms, and a verified modern AK-family kit for RU.
- **Clean PvP preset:** no AI, to measure capture flow and player XP without noise.
- **AI test preset:** four fixed guards per HQ in two groups of two, mirrored across teams. Use a short HQ patrol (150 m), limit the guard test to 200 m around the HQ, and replace losses after 180 s. No AI capture, XP, vehicle crews, or reinforcements. Keep this preset disabled until AI hostility and reclassification at coalition start/expiry are verified. No AI should attack a newly allied faction.

## 4. Construction, movement and map markers

- **Faster building:** Each valid shovel action applies **2× construction progress**, targeting half the normal build time with one engineer. No new resource cost. The two-slot cap and one-time build XP remain in effect. Measure five ground builds with the same prefab, player and interaction cadence at 1× and 2×.
- **Rucksack movement:** Exclude the worn backpack and its contents from the mass used for speed and sprint endurance. Other worn equipment, carried items outside the backpack, injuries and other normal movement effects still count. Backpack capacity and inventory weight display do not change. Compare identical loadouts with empty and full backpacks over a 100 m run and a sustained sprint, then move the same load outside the bag and verify normal penalties return. Use identical ground, stance and injury state.
- **Roof and terrace placement:** Allow marked, walkable roofs and terraces as alternate positions for existing sector build slots. Enable sandbags by default; enable the medical cover only if the specific surface has clearance. No heavy emplacements, blocked ladders or doors, intersecting pieces, unsupported edges or placements that float. Validate support and clearance at placement on the server. First check a legal ground build, a legal flat roof, an invalid edge and an occupied slot; then test reconnect and cleanup. Rooftop slots remain off until a specific building anchor is approved in Workbench.
- **In-game markers:** Show **seven public map markers** from match start. HQ markers show faction and site; exact spawn, aid and vehicle-service icons are own-faction only, even during a coalition. Sector markers show neutral, the owning faction, or contested with a distinct outline and text. Optional roof icons are owner-only at controlled sectors, after anchor validation. No live enemy or allied player/vehicle tracking. Server state drives ownership and contested status; test late join, capture, contest, coalition start/expiry and round reset. Start with the [Bohemia map marker API](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceSCR__MapMarkerManagerComponent.html) and verify visibility/replication in the engine.
- **Marker grids (100 m, easting northing):** Villeneuf `029 064` · Tyrone `050 089` · Chotain `069 060` · Montignac `051 069` · Gravette `040 078` · Entre-Deux `060 071` · Figari `051 054`. These are sample-layer anchors, not measured building entrances. The attached map is a coordinate diagram without terrain or roads.

## 5. Rules and acceptance

- **Match:** 18 players, 45 minutes. A sole eligible faction needs 45 s in a neutral/hostile sector. Hostile presence pauses progress. During a coalition, partner-owned sectors cannot be flipped and two eligible allied claimants without a sole claimant cannot progress. Each owned sector awards its owner one point every 30 s; highest score wins, ties draw.
- **Ranks:** +10 for one eligible heal/revive per casualty episode, no self-heals or friendly-fire farming; a shared +10 pool when a fixed build slot is completed for the first time; +25 for a capture if the player contributed at least 20 eligible seconds, once per player and sector per round. No kill XP. Thresholds: 0/30/75/150. No rank perks or persistence in this test.
- **Coalition:** From minute five, one pending bilateral vote at a time, open 60 s. At least two eligible players per team and strictly more than half of each team's starting eligible roster must vote yes. One active coalition lasts ten minutes, with a 30 s expiry warning. Failed proposals apply a three-minute cooldown. Scores, ownership and HQ access remain separate. Verify no duplicate reconnect ballots, third-team hostility and expiry while a sector is contested.
- **Build/test sequence:** bind the HQ and sector anchors in Workbench → verify building interactions and supply-off behaviour → three-client capture and scoring smoke test → six-client coalition and XP tests → RHS resource, armor and AI tests → 18-player road timing and PS5 join test.

**Status:** All seven map anchors were matched to the published layer and straight-line distances calculated. No exact building transforms or RHS prefabs have been bound in Workbench. No build, dedicated-server run, AI run or crossplay test is claimed. Build speed, backpack movement, roof placement and in-game marker behaviour are specified but not implemented or verified in the engine.
