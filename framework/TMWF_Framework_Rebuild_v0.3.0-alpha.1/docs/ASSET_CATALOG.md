# TMWF Asset and Map Catalogs

Prompt authoring uses symbolic asset IDs so the language model never needs to know or invent engine ResourceNames.

## Asset catalog

`Authoring/catalogs/TMWF_AssetCatalog.template.json` intentionally contains empty `resourceName` fields.

To populate a verified catalog:

1. Open Resource Manager in Workbench.
2. Select the real prefab/resource.
3. Run `TMWF Export Asset Candidates`.
4. Workbench appends verified candidates to `$profile:TMWF/asset_candidates.tsv`.
5. Merge them into a catalog:

```bash
python tools/TMWF_ScenarioAuthor.py import-assets \
  asset_candidates.tsv \
  --catalog Authoring/catalogs/TMWF_AssetCatalog.verified.json \
  --catalog-id vanilla_verified \
  --provider vanilla
```

## Map catalog

To capture named points:

1. Select an entity at the desired location in World Editor.
2. Run `TMWF Capture Map Point`.
3. Give it a stable ID such as `fob_alpha` or `extract_west`.
4. Workbench appends the position to `$profile:TMWF/map_points.tsv`.
5. Merge points into a catalog:

```bash
python tools/TMWF_ScenarioAuthor.py import-map-points \
  map_points.tsv \
  --map-id everon \
  --display-name Everon \
  --catalog Authoring/maps/TMWF_MapCatalog.verified.json
```

Catalogs may later be split by content pack, era or server. The Core remains vanilla-only; external Workshop dependencies belong in content adapters, not in TMWF Core.
