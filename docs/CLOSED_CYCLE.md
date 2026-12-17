# TMWF scenario development cycle

This draft builds on #6 and #3. It includes the independent NET probe from #5 and policy updates from #8. It adds no game files, engine binaries, agent installation, listener, remote gateway or release. Read [LEGAL.md](../LEGAL.md), [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md), [CONTRIBUTING.md](../CONTRIBUTING.md) and the [Hermes notes](../HERMES_INTEGRATION.md). This is a local non-commercial test for a lawfully installed game and Tools. Review the exact revision and installed terms before running.

## Verification record

For code revision [0176cf1](https://github.com/08Fuff10/TMWF-Cloud-Workbench-/commit/0176cf1e1963ef3abddb4213b3164e0a969256ad), [Bootstrap tests](https://github.com/08Fuff10/TMWF-Cloud-Workbench-/actions/runs/50031154926) ran 62 tests on Windows, all passing. Ubuntu passed 61 and skipped the Windows-only batch launcher. [Offline validation](https://github.com/08Fuff10/TMWF-Cloud-Workbench-/actions/runs/50031154942) also passed the framework checks including 12 framework tests. This is offline evidence. No game, licensed Workbench, live Hermes provider or multiplayer session ran in these jobs.

## First Windows session for #7

Use a short checkout path (e.g. C:\TMWF) in a disposable local workspace. Use a standard user account, Steam with the game and matching stable Tools, Python 3.10+ and the Python launcher. Open the game and Workbench once normally, verify vanilla operation and then close both. Keep Steam running. No credentials, account access, uploads or port forwarding are needed. Do not have a second copy of this addon active. Agree the commands with any volunteer before testing.

From the checkout in **Command Prompt**:

```bat
Test-TMWF.cmd setup
Test-TMWF.cmd smoke
```

- Setup creates/uses .venv, installs requirements-hermes.txt from the configured Python package source and runs the offline control. Review the dependency first. To repeat only the offline step use `Test-TMWF.cmd offline`.
- Smoke explicitly starts both applications. If they share a non-default Steam library, use `Test-TMWF.cmd smoke "D:\SteamLibrary\steamapps\common"`. For separate libraries or another layout use `.venv\Scripts\python.exe -m tmwf_cycle smoke --native "FULL_PATH_TO_WORKBENCH_EXE" "FULL_PATH_TO_GAME_EXE"`. Use ArmaReforgerWorkbenchSteamDiag.exe and preferably ArmaReforgerSteamDiag.exe. The launcher may fall back to ArmaReforgerSteam.exe. A Steam handoff without evidence blocks the test.
- Each stage has a 600s timeout by default. Inspect the console on failure, then check for any leftover child process before retrying. Never run unknown code from a PR on an unattended credentialed Windows runner.
- For a separate, optional check of an already open disposable project, use `.venv\Scripts\python.exe workbench_net.py status --execute`, then close Workbench. See [NET probe](ENFUSION_INTEGRATION_REVIEW.md). The cycle starts its own processes with a specified addon and fresh profiles. A status response on port 5775 cannot identify a tested revision.

### What the control checks

The offline control builds a two-objective plan from a short English request and checks the dependency chain. The native control uses the default Autotest world. The logical map ID in that plan is **not** evidence of loading Everon. No prefab or map export is needed for this control.

1. Copy the framework scripts and addon descriptor to a new run directory. Add the test case from the template with a unique run ID. Validate the PC scripts.
2. Add a uniquely named invalid script to that copy. Require compiler failure (-1 or its unsigned equivalent) and a diagnostic naming that file. Remove it in a finally block.
3. Recompile, compare the source fingerprint and stop on unexpected status. A failed initial compile prevents the control.
4. Send the exact plan to the World Editor import plugin in dry-run mode. Compare counts and require zero unresolved directives. No editor world is saved.
5. Start the game with the isolated addon, profile and `-autotest` class. Parse and apply the plan through TMWF services. Check locks and prerequisites, activate and complete objectives in dependency order. On indexed runs, request the reviewed world, inspect bindings and test each target prefab spawn, distance and cleanup. Require process success, matching log and receipt, run ID, plan hash, build and unchanged tested sources. These checks detect stale evidence on a trusted host, not malicious falsification.

The test template is uncompiled here. Host verification must establish module discovery, script compatibility, profile layout, version string, plugin/load order, log formats and game exit behaviour. Evidence missing at any stage stops the cycle. Do not weaken the gates just to get a green result.

## Indexed scenarios

The local index uses the two existing plugins. Export a reviewed selection of .et prefabs from **TMWF Export Asset Candidates** and named points from **TMWF Capture Map Point** for one map at a time. They append pipe-separated rows even though their filenames end in .tsv. Start with new files. Select stable lowercase symbols and use categories `objective`, `spawn` or the explicit location category. The exporter default provider is `vanilla`. Keep raw files and paths local. No automatic scanning of game archives.

Use a private working folder such as `runs/local`. Create metadata.json with your verified values. Angle brackets below identify required replacements. Use the actual Workbench ResourceName of an authorized disposable test world on that map.

```json
{
  "map": "everon",
  "world": "<actual world ResourceName ending in .ent>",
  "game": "<numeric game build>",
  "tools": "<matching numeric Tools build>",
  "packs": {},
  "capabilities": []
}
```

If needed, each packs entry is a symbolic key mapping to an object with `guid` (uppercase 16 hex), `installed` and `required` (exact dotted version strings). Use an isolated directory containing only the reviewed addon subdirectories with addon.gproj files. Pass that directory via `--pack-dir` to native runs. This checks declared versions and local project GUIDs, not every transitive mod dependency or binary. Metadata and capabilities are operator declarations. Game build is checked against the runtime receipt. Tools version is not independently discovered.

After setup activate the venv with `call .venv\Scripts\activate.bat`. On Linux use a Python 3.10+ venv and `python -m pip install -r requirements-hermes.txt` for offline use only.

```bat
python -m tmwf_cycle index --metadata runs/local/metadata.json --points runs/local/map_points.tsv --assets runs/local/asset_candidates.tsv --out runs/local/index.json
python -m tmwf_cycle diff runs/local/old.json runs/local/index.json
python -m tmwf_cycle run --spec runs/local/mission.json --index runs/local/index.json
```

Omit --assets for a plan without prefabs. Only use diff when a previous index exists. Exit 3 means changes were found. Compare changed points, resources, packs, capabilities or versions before re-approving. To use the built-in English prompt compiler replace --spec with `--request runs/local/request.txt`. Review the generated specification against the request; this parser is heuristic.

To run the reviewed spec on Windows, use the canonical SHA-256 printed by index or the offline run. Inspect the actual index first. This operator checkpoint does not authenticate third-party content.

```bat
python -m tmwf_cycle run --spec runs/local/mission.json --index runs/local/index.json --approve-index REVIEWED_SHA256 --steam-common "D:\SteamLibrary\steamapps\common"
```

For reproducibility use the reviewed final candidate.json as the next --spec. Only a new output directory is accepted. Missing resources, ambiguous unassigned choices, invalid versions, unsupported counts and unresolved locations block the build. Night Raid needs real points, target assets and explicit group/vehicle asset mappings. No invented GUIDs are used.

## Corrections and review

Default mode never calls Hermes. Only after approving provider terms, privacy, cost and a dedicated restricted profile, add `--hermes PROFILE PROVIDER MODEL` to run. The live agent sees the request, schema and contract for generation, or symbolic point options for selection. It is not sent compiler logs or private export paths. Treat provider sessions as external and the CLI tool settings as insufficient isolation on their own.

- One shared budget of at most three corrections. Set `--repairs 0` for check-only behaviour. One correction can bind multiple locations. This is not a provider billing cap.
- Invalid new generations receive limited feedback. A supplied --spec must already validate. Explicit bindings are fixed. Auto locations prefer exact matching IDs or a single compatible candidate. With several candidates the agent may select only listed symbols. A confirmed misplaced target excludes that point on retry. Each new attempt revalidates and rebuilds. One point may serve multiple objectives; review placement before testing.
- No model-generated command or script patch executes. Optional compiler fixes must be pre-reviewed locally. Create a JSON array with entries containing exactly `id`, `file` (e.g. Scripts/Game/TMWF/Scenario/TMWF_ScenarioPlan.c), `before_sha256` (raw file bytes, lowercase), `diagnostic` (specific literal substring on the SCRIPT (E) line containing that path), `old` (one exact match), and `new` (replacement). Use UTF-8. Review the exact edits. Run `python -m tmwf_cycle inspect-fixes runs/local/fixes.json`, then explicitly add `--fixes runs/local/fixes.json --approve-fixes REVIEWED_SHA256` to a native command. No unverified real-world fix is bundled. Only a unique diagnostic match on the initial compiler stage with the right source hash can select one approved edit per retry. A fresh copy is made, prior edits replayed and the full sequence rerun. Ambiguity, repeated fixes and unknown errors stop the run.

## Evidence and boundaries

Each run creates a private runs/cycle-*/report.json, candidate, plan, adapter manifest and relevant correction records per attempt. Native runs also retain local logs, isolated profiles and copied scripts. Never push these folders. Share only a manually redacted summary with permission: commit, game/Tools builds, stage statuses, control outcome, exit status, scenario or logic scope, and minimal diagnostic category.

| Outcome | Meaning |
| --- | --- |
| offline_pass | Schema, TMWF semantics and plan checks passed. Engine not run. |
| native_smoke_pass | Only the described native checks passed on that host. |
| blocked / exit 2 | Evidence, input, dependency, execution or repair failure. Inspect reason and last stage. |

Release readiness is always false. ENCOUNTER and VICTORY remain pending gameplay directives. No proof of player spawning, AI tactics, end-to-end mission victory, saved World Editor sub-scenes, network replication, dedicated server or PS5 compatibility. The model cannot remotely control this PC from ChatGPT. No automatic publication.

References: [Startup parameters](https://community.bistudio.com/wiki/Arma_Reforger:Startup_Parameters), [Workbench plugins](https://community.bistudio.com/wiki/Arma_Reforger:Workbench_Plugin), [Autotest framework](https://community.bistudio.com/wiki/Arma_Reforger:Autotest_Framework), [test runner](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceSCR__TestRunner.html). The test uses project services, not the unavailable SCR_TestLib example helper.
