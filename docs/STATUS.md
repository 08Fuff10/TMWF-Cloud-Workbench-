# Linux completion status

Evidence date: 2 December 2026. Starting main commit: `e07499fa167db12d03ed560b2967f43f7f55a9e5`. Development version: `0.2.0-dev`.

The software preparation is implemented; the Linux Workbench MVP is not accepted. No original Workbench executable, licensed game installation, cloud rental, personal Steam login, genuine compiler run or real phone-to-host test was available during this task.

| Step | Current state | Actual evidence / remaining gate |
| --- | --- | --- |
| 1. Repository and independent probe | Implemented | Separate Linux branch; disposable probe generator; pull request review still required |
| 2. Suitable Linux host | Investigated, blocked | Current workspace: Debian 13, x86-64, 9 logical CPUs, about 9.73 GiB RAM / 18.4 GiB free, no GPU/display/Steam/Proton; user confirmed no existing host and requested no new booking; no suitable free desktop host confirmed |
| 3. Remote access | Software prepared | SSH-only phone helper; no new host access configured, no real phone test |
| 4. Steam, Proton, game and Tools | Blocked | Python/Git available for development; required runtime installation and personal Steam login absent |
| 5. Interactive Workbench | Blocked | Needs the authorized prepared host and a real editor session |
| 6. Original compiler controls | Harness prepared, unvalidated | Three-stage candidate/error/restored harness, hashes and evidence; no original compiler run |
| 7. Linux runner | Implemented, synthetic-tested | Proton path/prefix/environment, Tools cwd, Z: paths and explicit addons |
| 8. Logs and failures | Implemented, synthetic-tested | Explicit success, error precedence, fresh fallback bytes, bounded logs, lock and descendant cleanup; real-log calibration pending |
| 9. Tests and CI | Local tests pass; CI results tracked in GitHub | 62 tests on Linux/Python 3.12.16, including synthetic process/protocol flows; CI matrix Ubuntu/Windows × Python 3.10/3.13; see the checks on [PR #1](https://github.com/08Fuff10/TMWF-Cloud-Workbench-/pull/1) for the current commit |
| 10. AI integration | Adapter implemented | stdio messages and local API lookup tested with fixtures; actual external AI client and installed API corpus not connected |
| 11. Bounded repair | Implemented, synthetic-tested | Isolated copy, validated script edits, persisted three-attempt maximum, cumulative diff; original-compiler/model acceptance pending |
| 12. Package and game runtime | Backend implemented, unvalidated | Separate pack command and synthetic artifact checks; no genuine PAK or game/console load test |
| 13. Phone and recovery | Software prepared, partially tested | Detached worker tested after submitter exit; reboot-state detection tested; actual SSH/phone, full host restart and backup recovery pending |
| 14. Operation and final release | Documentation prepared | Installation, costs, evidence and recovery documented; measured cloud costs, owner license choice and accepted release still pending |

## What the tests establish

They exercise the Python implementation, real operating-system subprocess/timeout behavior, synthetic launcher valid/error/restored outcomes, stdio JSON-RPC, repair isolation and limit persistence, local documentation lookup, detached-worker evidence and SSH command quoting. A fake `.exe`, synthetic Proton script or mock report is never native Enforce compilation. All reports keep `native_acceptance_confirmed: false`.

## What is needed next

A suitable authorized Linux host with enough persistent storage and a functioning desktop/graphics stack, the user's Steam login and installed matching game/Tools versions. Once available, the documented doctor and acceptance commands can be run without rewriting the code. A host/server address alone is not proof that access or permissions exist; no credentials should be posted in chat or committed.

## Cost and publication record

No new paid cloud resource or AI API was provisioned or called. Existing account/subscription costs were not audited. The pull request is the review artifact; no merge, public runtime service, Workshop upload, release tag or license grant is performed automatically.
