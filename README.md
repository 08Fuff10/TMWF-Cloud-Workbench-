# TMWF Cloud Workbench

Develop Arma Reforger mods on a Linux host using the original Windows Enfusion Workbench through Steam Proton, with a Python runner, local MCP tools and SSH access from a phone.

**Status: 0.2.0-dev, experimental Linux implementation.** Local synthetic process/protocol tests pass. Original Workbench compilation, real PAK creation, editor usability, an external AI-client connection and phone-to-cloud acceptance have not been verified. No cloud host has been provisioned and no Steam login has been performed by this project task.

## Project language

English is the sole language for project documentation, communication, status reports, user-facing text and saved deliverables. Use English for code comments, new descriptive identifiers, filenames, commit messages and pull request content. Preserve existing technical identifiers, proper names, version numbers and source URLs. See [AGENTS.md](AGENTS.md) for the corresponding contributor instruction.

## What is implemented

| Component | Available behavior | Evidence so far |
| --- | --- | --- |
| Runner | Native Windows or Linux/Proton launch, explicit paths/prefix, unique profiles, reports, locking and timeout cleanup | Synthetic subprocess tests |
| Validation | Explicit validation text plus exit status and fresh logs; errors override success | Synthetic positive/negative controls |
| Local packing | Separate ResourceManager invocation, new output directory, PAK size/hash inventory | Synthetic artifact test |
| Host doctor | Read-only installation, disk, graphics and display inventory | Executed in the development environment; blocked for Workbench |
| MCP | Local stdio adapter, pinned protocol 2025-06-18; project reads, local API lookup, validation and isolated repairs | Real stdio exchange and synthetic integrated repair |
| Repairs | External client supplies script edits; persisted maximum of three attempts | Synthetic process and state tests |
| Phone access | SSH job submission/status/download; worker survives submitter exit | Local detached-worker and argument-quoting tests; real phone/SSH link pending |

## Linux quick start

Use an authorized Linux x86-64 host with a functioning desktop/graphics stack and enough storage for the game, Tools, Proton and mods. Install Steam and matching Arma Reforger/Tools versions using your own authorized account. Launch the Tools through Steam once to initialize their prefix. Python 3.10+ and Git are required; the included adapter has no Python package dependencies.

Copy `workbench.example.json` to `workbench.local.json` and replace every example path with the actual installation. Point `project` to an addon created/opened successfully in Workbench. `prefix` means the compatdata directory containing `pfx`, not `pfx` itself. After validation, retain the exact tested Proton version rather than relying on automatic selection.

```bash
cp workbench.example.json workbench.local.json
python3 workbench_doctor.py --settings workbench.local.json
python3 cloud_compile.py --settings workbench.local.json --dry-run
```

The doctor exits nonzero while prerequisites are missing. A dry run starts nothing and writes no run directory; inspect `ready_to_attempt` and `preflight_errors` even when its exit code is zero.

On the prepared host, run the disposable compiler controls. The destination must not already exist:

```bash
python3 acceptance_control.py --settings workbench.local.json --destination /home/cloud/tmwf-controls/first-run --run
```

This generates a candidate addon, runs valid / deliberate syntax error / restored controls, saves the original logs and restores the script. Its format must still be verified with the installed Workbench. A failed scaffold is not proof that all Linux execution is impossible. Start with a known-good Workbench-created addon if needed.

```bash
python3 cloud_compile.py --settings workbench.local.json
python3 cloud_compile.py --settings workbench.local.json --action pack
```

Packing and validation are separate. No command publishes to Workshop. The interactive editor and real mod runtime need separate acceptance after compiler control results are understood.

## Reading results

Each actual attempt writes `report.json` and collected logs under the configured output directory. Reports include command arguments, selected launch environment, process return code, duration, compiler/project hashes, available Steam build IDs and artifact hashes. They never dump the inherited environment.

- `validation_reported_success`: the process returned zero, no recognized errors appeared and explicit validation-success text was collected. The parser is heuristic until calibrated on actual Workbench logs.
- `pack_artifacts_created`: fresh nonempty PAK files exist and no recognized process/log failure was found. This does not establish that the package loads in the game.
- `unconfirmed`, missing/incomplete logs, failed preflight, timeouts and process errors are unsuccessful outcomes.
- `native_acceptance_confirmed` remains false: the tools report observations; project acceptance also requires genuine installed-compiler controls, editor/runtime tests and review.

Stale fallback log contents are excluded. The default collection limits are 16 MiB per log and 64 MiB total; exceeding them yields `log_collection_incomplete`. Review and retain the original large logs separately before adjusting limits.

See [Linux operations](docs/LINUX.md) for graphics/session paths, host choices, backup and recovery. Windows callers can still use `cloud_compile.py --launcher native` with Windows paths; `--warp` is limited to that backend. The default validation configuration is now `PC`; specify `--config ALL` explicitly when required.

## MCP and bounded repairs

Adapt `mcp.example.json` to an actual compatible MCP client running on the prepared host. This is a local stdio server with no network listener. It does not automatically connect to ChatGPT or any other hosted client. `api_search` searches the installed, unpacked Workbench API documentation when `--api-root` is supplied; search bounds and incomplete scans are reported.

The client can read project files and call `compile_project`. `repair_start` creates a separate project copy and runs its baseline. If compiler errors are recognized, `repair_apply` accepts up to 12 script edits totaling at most 100,000 UTF-8 bytes per attempt, and runs validation again. The session persists a maximum of three repair attempts, a cumulative diff and report history. Ambiguous results stop the session. Repairs never merge themselves into the original project.

The adapter contains no model, paid API call or self-generating repair logic: the attached AI client proposes edits. The existing external Enfusion MCP projects are optional references; their live Workbench bridge is not required by this workflow.

## Access from a phone

The host needs an existing authorized SSH connection and the same desktop-session access used for the successful Proton test. No public Workbench/MCP port is opened. On Termux with Python and OpenSSH, copy `phone_remote.py` and replace the example host/paths:

```bash
python3 phone_remote.py doctor --host cloud@YOUR_HOST --remote-dir /home/cloud/TMWF-Cloud-Workbench --settings /home/cloud/TMWF-Cloud-Workbench/workbench.local.json
python3 phone_remote.py start --host cloud@YOUR_HOST --remote-dir /home/cloud/TMWF-Cloud-Workbench --settings /home/cloud/TMWF-Cloud-Workbench/workbench.local.json
```

`start` returns a job ID. Use `status --job RETURNED_JOB_ID` with the same connection arguments. `download --job RETURNED_JOB_ID --output job-evidence.zip` retrieves the report and only its recorded logs/artifacts; the local output must not already exist. SSH authentication and host-key verification use the existing OpenSSH configuration. A missing/untrusted connection fails rather than prompting for a password inside the helper.

Jobs persist evidence across disconnection. A host reboot interrupts an unfinished job; status reports that interruption instead of pretending it completed or restarting billable work.

## Tests and project state

```bash
python3 -m unittest -v
```

The suite uses synthetic logs, fake compiler subprocesses and generated protocol fixtures. It does not install Steam, compile Enforce Script or produce genuine game packages. CI runs Python 3.10 and 3.13 on Ubuntu and Windows; Linux-specific process tests are skipped on Windows.

[Current completion status and remaining gates](docs/STATUS.md) maps the 14 project steps to actual evidence. Keep real runs, personal paths, credentials, game data and repair workspaces out of version control. The project license is still undecided; this change does not add a license on the owner's behalf.

## Primary references

- [Bohemia Workbench startup parameters](https://community.bistudio.com/wiki/Arma_Reforger:Startup_Parameters)
- [Bohemia validation/exit-code issue](https://feedback.bistudio.com/T181951)
- [Valve Proton](https://github.com/ValveSoftware/Proton)
- [Linux launch observations by the Enfusion MCP maintainer](https://github.com/fma-rc/enfusion-mcp/blob/1225442b09d20c49fc9ab6f5d2e2b1d8e7c9668c/docs/LINUX_PROTON.md)
- [MCP stdio transport](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)
- [MCP tool messages](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)
