# TMWF Crossbow RapidCycle — verification record

Baseline: `433ce448413e279bc139e9adcd13d4743f9844f5` (Crossbow).

| Check | Result | Evidence |
| --- | --- | --- |
| Recursive GitHub tree retrieval | Completed | Tree `3753f9df084b3d52ebf7654e20c87716418474b0`; untruncated |
| Crossbow versus main comparison | Completed | Crossbow was 2 commits ahead and 7 behind main at review time |
| Source-file metadata inventory | Completed | 12 models and 2 material/texture files; register records exact blob IDs |
| Duplicate content metadata | Observed | Some model files at different LOD names share identical blob IDs. This is not a visual or performance assessment. |
| Material reference text | Observed | Existing material names a tracked PNG |
| Baseline bootstrap workflow | Passed historically | [GitHub Actions run 51710694750](https://github.com/08Fuff10/TMWF-Cloud-Workbench-/actions/runs/51710694750); not an asset or engine test |
| Metadata checker unit tests | Passed locally (8/8) | Python unittest with synthetic entries; no models opened |
| Register against GitHub metadata | Passed locally | Direct comparison against the retrieved tree and CLI test with a temporary metadata-only Git index. Native binary contents were not checked. |
| New visual metadata workflow | Observed queued on prior commit | [GitHub Actions run 52856515703](https://github.com/08Fuff10/TMWF-Cloud-Workbench-/actions/runs/52856515703); no successful completion confirmed at this review |
| Project identity and documentation consistency | Locally verified | 11/11 local unit tests passed (8 existing plus 3 identity checks); no engine or gameplay validation |
| Additional source byte-level inspection | Completed with material findings | [Source asset quality review](ASSET_QA.md); 14/14 identities verified, visual sign-off pending |
| Manufacturer source and publisher verification | Completed (2026-12-31) | [Manufacturer reference review](MANUFACTURER_REFERENCE.md); reference availability and contact verified, rights unconfirmed |
| Source visual comparison and reference rights | Pending | No verified reference set or rendered comparisons |
| Native Workbench import, PC and PS5 presentation | Not run | No licensed running Workbench host available in this review |
| Gameplay / native compile / multiplayer | Not run | Outside this visual metadata review |

The initial recursive tree review inspected file metadata only. The subsequent source asset quality review inspected the registered files at the byte and container level; no model was rendered or modified. The existing project automation was inspected at configuration level. The new CI job performs metadata checks only.
