# Release process

## Channels

- `alpha`: architecture may change; engine gates can still be open.
- `beta`: Workbench compile, prompt-import and core multiplayer gates passed; feature-complete candidate.
- `stable`: dedicated-server, persistence, generated-scenario, migration and supported crossplay matrix passed.

## Before packaging

1. Run `python tools/TMWF_RunTests.py`.
2. Rebuild the example prompt pipeline and inspect its warnings.
3. Confirm no unexpected dependencies in `addon.gproj`.
4. Confirm Framework/API/Config/Save/ScenarioSpec/ScenarioPlan versions.
5. Review `CHANGELOG.md`.
6. Run every available Workbench acceptance gate.
7. Create the package with `python tools/TMWF_PackageRelease.py`.
8. Verify the generated SHA-256 and ZIP integrity.

Alpha packages must keep `engineValidated` set to `false` until the actual engine gates have passed.
