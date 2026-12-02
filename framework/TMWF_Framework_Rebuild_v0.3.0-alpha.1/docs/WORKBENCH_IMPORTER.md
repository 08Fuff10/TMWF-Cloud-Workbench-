# TMWF Workbench Scenario Tools

TMWF includes three scenario-authoring Workbench plugins.

## TMWF Import Scenario Plan

World Editor plugin that reads a `.tmwfplan` file.

- Dry Run is on by default.
- It validates the plan header and counts unresolved assets.
- Non-dry-run imports are blocked when unresolved assets exist unless explicitly allowed.
- Resolved `ENTITY` directives are created in the current entity layer inside one undoable World Editor action.
- CLI parameters are prepared as `-tmwfPlan`, `-tmwfDryRun` and `-autoclose`.

The importer does not yet claim to generate a complete Bohemia Scenario Framework hierarchy. `Authoring/adapters/ScenarioFrameworkMappings.json` and the generated `*.scenario_framework.json` file describe the intended task/spawn mapping, while actual hierarchy/component generation remains an engine acceptance gate.

## TMWF Capture Map Point

World Editor plugin that records the selected entity's origin under a symbolic ID. The output is a TSV candidate file that is merged into a JSON map catalog by the Python authoring tool.

## TMWF Export Asset Candidates

Resource Manager plugin that records actual selected ResourceNames and source paths. These are then merged into verified asset catalogs. This is the only supported way for the authoring pipeline to learn engine resources without a manually curated verified catalog.

## CLI automation

Workbench supports invoking plugins through command-line parameters. Once these plugin scripts pass the real Workbench compile gate, the same interface can be used as the basis for CI/cloud automation.
