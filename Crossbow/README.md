# TMWF Crossbow RapidCycle | visual asset review

Status: pre-production visual review, not a playable or release-ready addon.

Project ID: `TMWF_Crossbow_RapidCycle`. RapidCycle is the selected fictional display name. Legacy filenames and Git blob identities are retained for traceability. The working name does not establish licensing clearance or an actual configured Workbench addon.

This directory owns the review records, QA and handoff documentation for the existing visual game assets. The original source files stay at their existing paths to preserve the baseline. The broader TMWF framework is a separate project.

- [Project identity](project.json): public working name, intended platform and validation status.
- [Asset register](asset-register.json): tracked source inventory and Git blob identities.
- [Development plan](DEVELOPMENT_PLAN.md): review sequence and acceptance criteria.
- [Manufacturer reference review](MANUFACTURER_REFERENCE.md): verified primary sources, rights contact and visual review scope.
- [Provenance review](PROVENANCE.md): rights and evidence status.
- [Source asset quality review](ASSET_QA.md): file-level inspection results and unresolved visual issues.
- [Verification record](VERIFICATION.md): completed and pending verification.

Run the metadata-only audit from a clean Git checkout:

```sh
python3 Crossbow/tools/audit_assets.py
python3 -m unittest discover -s Crossbow/tests -v
```

The audit checks tracked paths and source identities against the reviewed baseline. It does not open or convert models, check visual fidelity, certify rights, compile an addon or test engine compatibility. See the repository's [legal policy](../LEGAL.md).
