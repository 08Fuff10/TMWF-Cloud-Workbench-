# MEY Interceptor v0.1 – native Workbench handoff

## Source

- GitHub Actions workflow: .github/workflows/blender-export.yml
- Successful export run: https://github.com/08Fuff10/TMWF-Cloud-Workbench-/actions/runs/51661739037
- Download artifact **MEY-Interceptor-FBX-Ready** (expires 2027-01-07).
- Contains 3 body LOD FBX files, magazine FBX and bolts FBX.

## Windows / Enfusion Workbench steps

1. Install Arma Reforger Tools and create/open a mod project (e.g. TMWF_Interceptor).
2. Copy the FBX files into the mod source directory Assets/Weapons/Interceptor/.
3. Register/import the FBX files using Workbench Resource Browser; inspect model scale, orientation, materials and pivots. The imported game resource must be a usable .xob.
4. In the vanilla resource browser locate Prefabs/Weapons/Core/Rifle_Base.et. Right-click and select **Inherit in...**. Save the generated native prefab as Prefabs/Weapons/TMWF_Interceptor_base.et. Do not copy the .et.template as a real prefab.
5. Set the inherited MeshObject to the imported body LOD0 resource. Add/configure RigidBody with Model Geometry, inventory attributes and other required components. Check collision geometry.
6. Configure WeaponComponent/MuzzleComponent: safe and single-shot fire mode, valid compatible vanilla test magazine and ammunition/projectile, barrel_muzzle and barrel_chamber pivots. For v0.1 use a matching vanilla rifle configuration as a placeholder, not a fictional custom bolt implementation.
7. Configure SightsComponent/eye pivot, hand placement and a working vanilla animation setup. The included socket locations are approximate and must be adjusted in Workbench.
8. Create a second inherited native prefab Prefabs/Weapons/TMWF_Interceptor.et from the completed base prefab, and use it as the test-spawnable variant.
9. Place/spawn the prefab in World Editor. Test pickup, aiming, firing, projectile impacts, reload, inventory and dropped physics. Fix Workbench validation and script errors.
10. Commit the actual generated .et, .meta, imported resource files, animation/material dependencies and any necessary mod project config. Do not commit generated cache files.

## Script

Scripts/Game/TMWF/Weapons/TMWF_InterceptorPrototype.c only contains prototype metadata. It is not a custom firing/reload component. The first playable version uses Workbench's built-in weapon components and temporary vanilla ammo. A functional repeating crossbow, custom bolts, ballistics, animation and multiplayer replication are future tasks.

## Validation

The GitHub Blender workflow verifies only FBX file existence. Native Workbench import, prefabs, gameplay, PS5 deployment and workshop publishing have NOT been tested.

## References

- https://community.bistudio.com/wiki/Arma_Reforger:Weapon_Creation/Prefab_Configuration
- https://community.bistudio.com/wiki/Arma_Reforger:Weapon_Animation/Setup
