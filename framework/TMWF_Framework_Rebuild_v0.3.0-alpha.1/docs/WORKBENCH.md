# Workbench integration

The project includes Workbench helpers in `Scripts/WorkbenchGame` plus external authoring/static tooling in `tools/`.

## Included Workbench helpers

- `TMWF Project Audit`: reports basic project script counts.
- `TMWF World Bounds`: reports current World Editor bounds for map-adapter setup.
- `TMWF Import Scenario Plan`: validates a `.tmwfplan` and, after dry-run validation, can create resolved `ENTITY` directives in World Editor.
- `TMWF Capture Map Point`: records a selected entity origin for a verified map-point catalog.
- `TMWF Export Asset Candidates`: exports actual selected ResourceNames from Resource Manager for verified asset catalogs.

## Static commands available without Workbench

```bash
python tools/TMWF_ScenarioAuthor.py --help
python tools/TMWF_StaticValidate.py
python tools/TMWF_ArchitectureAudit.py
python tools/TMWF_RunTests.py
python tools/TMWF_PackageRelease.py
```

## Real Workbench gate

Use the current Arma Reforger Tools, reload both game scripts and Workbench scripts, then execute `docs/ACCEPTANCE.md`.

The scenario importer defaults to Dry Run. Keep it that way until the project and plugin scripts compile in the real Workbench and the selected plan has no unexpected unresolved resources.

Workbench supports editor plugins and command-line plugin invocation, so these checks can later become an engine CI/cloud runner. Static tests remain useful but are not an Enforce compiler.
