# Crossbow: independent Arma Reforger implementation plan

Status: planning/reference review only. No native Workbench test or playable build is claimed.

## Reference mods (behavioral reference only)
- LX-400 Compound Crossbow: https://reforger.armaplatform.com/workshop/6AD80844733909B3-LX-400CompoundCrossbow (APL-ND: do not copy assets, scripts, configurations, animations or sounds).
- Military Crossbow: https://reforger.armaplatform.com/workshop/3CBDFAB9713149BE (inspect license before any reuse; assume no permission).
- Implement independently, using our own photographs, geometry, sounds and animation assets. Seek permission for any branded names, artwork or third-party assets where necessary.

## Minimum playable milestone
1. Confirm own 3D source model, Blender export, texture rights and scale.
2. Import mesh and textures in Arma Reforger Workbench; verify material paths, transforms and collision.
3. Build a weapon prefab from a suitable vanilla weapon archetype, using independently authored configurations.
4. Implement one bolt per shot, fire/reload states, bolt projectile and damage; do not claim these work until tested.
5. Connect first-person/world meshes, attachment points, inventory icon and Game Master/arsenal availability.
6. Implement and verify draw/release animations and audio; use temporary original placeholders if needed.
7. Test local firing, reload, bolt trajectory, hit registration, multiplayer replication, dedicated server and console compatibility.
8. Capture native Workbench compile logs, in-game video, and reproducible test results before release.

## Test evidence checklist
- [ ] Blender export exists and can be opened
- [ ] Workbench imports meshes without errors
- [ ] Weapon prefab resolves all resource references
- [ ] Enforce Script compiles natively (if scripts are used)
- [ ] Weapon spawns and equips in Game Master
- [ ] Bolt fires and registers damage
- [ ] Reload works consistently
- [ ] Animations and sound play
- [ ] Dedicated-server multiplayer test passes
- [ ] PS5 Workshop deployment test passes

## Hand-off for Workbench tester
Open the Crossbow branch, identify the actual addon project (.gproj) and asset folder, then report missing dependencies and import errors. Do not copy reference-mod files. Run a native Workbench compile and send full log plus screenshots. If the prefab is usable, spawn it in Game Master and record a short firing/reloading clip. Report pass/fail for each checklist item.

## Limitations
This file is a work plan, not an implemented prefab, script or validated asset. Native testing requires a licensed Arma Reforger Tools/Workbench environment.
