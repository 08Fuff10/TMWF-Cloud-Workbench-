# Linux installation and operation

This procedure prepares an original Windows Workbench installation on a Linux host through Proton. The implementation is experimental until that host/version combination passes the real controls and interactive/runtime checks below. The source branch can be developed without Steam or a GPU.

## 1. Host choice and cost boundary

Use Linux x86-64, a working desktop session, graphics/Vulkan support and persistent storage for licensed game data, Tools, the Proton prefix, source and logs. Verify the chosen GPU driver with the distribution's Vulkan diagnostic utility; detecting `/dev/dri` alone does not establish functional Vulkan.

The doctor uses 80 GiB of free space as a planning allowance, not an official requirement or a guarantee of sufficient capacity. Measure actual installation and mod sizes. Record RAM, CPU, GPU/driver, distribution, Proton version, Steam game/Tools build IDs and free storage.

The development workspace checked on 2 December 2026 has about 18.4 GiB free, no detected GPU or display session, and no Steam, Proton or game/Tools installation. It is being used for code and synthetic tests. It has not been selected as a working Workbench host.

Free-resource research does not establish an available suitable desktop host:

| Route checked | Official information | Decision for this project |
| --- | --- | --- |
| Existing user-owned Linux machine | User confirmed that no host exists yet | Best next check; no new rental is necessary if suitable hardware already exists |
| OCI Always Free | AMD micro has 1 GB RAM; the larger free Ampere offer is Arm | Neither is a confirmed fit for this x86-64 desktop/Proton workflow |
| GitHub Codespaces personal allowance | Limited metered core hours and GB-month storage; excess usage can be charged | Useful development option; no verified Workbench desktop/graphics installation selected |
| Commercial Linux GPU host | Requires a concrete vendor quote, storage and account access | Not booked; cost approval and host details still needed |

Sources checked 2 December 2026: [Oracle Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), [GitHub included usage](https://docs.github.com/en/billing/reference/product-usage-included). GB-month allowances are billing units, not a hard statement about the disk size a Codespace can expose. No free GPU claim or permanent-zero-cost promise is made.

Before a new paid booking, record compute per hour, persistent-disk cost while stopped, snapshots, traffic, taxes and the maximum approved spend. No booking, account upgrade or resource creation has been performed by this implementation task. Existing subscription costs are not measured by the tools.

## 2. Install and initialize on the authorized host

1. Use a normal user account with the already authorized SSH/desktop connection. No helper opens ports or changes SSH/firewall settings.
2. Install Python 3.10+, Git, the distribution's compatible graphics/Vulkan stack, Steam and a Proton version supplied by Steam. Use official distribution/vendor sources.
3. The user completes personal Steam authentication. Install game and Tools from matching stable/experimental version lines; do not copy private game data into this repository.
4. Launch the Tools through Steam once under Proton. Confirm that the compatdata directory for Tools app ID 1874910 contains `pfx`.
5. Open a known-good project interactively. Confirm base-game dependency resolution, basic editing and saving. Record the working Proton build and actual Workbench executable path.
6. Copy the example configuration, replace its paths and run the doctor and a dry run before an actual attempt.

The Linux developer reference identifies three launch details to check locally: the Tools directory as working directory, explicit base-game addons, and usable Windows drive mappings. The runner implements those choices and uses the default Proton `Z:` mapping. The referenced direct NET API bridge is not part of this runner's required path. [Maintainer reference, pinned commit](https://github.com/fma-rc/enfusion-mcp/blob/1225442b09d20c49fc9ab6f5d2e2b1d8e7c9668c/docs/LINUX_PROTON.md).

## 3. Desktop session when launching over SSH

An SSH session may not inherit the display/session variables from the working desktop. In that case, set `launch_env` in the local configuration to values from that user's functioning desktop. Supported keys are `DISPLAY`, `WAYLAND_DISPLAY`, `XAUTHORITY`, `DBUS_SESSION_BUS_ADDRESS`, `XDG_RUNTIME_DIR`, `VK_ICD_FILENAMES` and `VK_DRIVER_FILES`. The runner preserves other inherited environment variables without printing them.

These are session/driver selections, not new authentication credentials. Do not copy cookie or password contents into the configuration. Validate access as the same user and record which session was tested; example display numbers must not be assumed to match another host.

Use explicit paths for Proton and the prefix after the first successful experiment. Auto-detection is a convenience; it does not pin a known working version. The native Windows `--warp` option is rejected by the Proton backend because its presence does not establish a working Linux software renderer.

## 4. Genuine compiler controls and local packing

First confirm a Workbench-created addon, then generate a disposable test addon with `acceptance_control.py`. The generated format is a candidate based on the public GameProject structure; it has not yet been accepted by an installed compiler in this project.

Run the three stages on one disposable project: valid candidate, deliberate syntax error, original restored. The bad-stage error must name `TMWF_CompileProbe.c`. The harness records script hashes for all stages, requires matching compiler hashes, saves run directories and restores the candidate script. An unrelated dependency error does not satisfy the negative control.

Inspect original log text and process codes. Exit zero alone is insufficient. New or appended fallback log bytes are collected; unchanged old log successes are not reused. An unknown format remains `unconfirmed` until inspected. The runner does not combine `-validate` with `-packAddon` or `-exitAfterInit`; [Bohemia's issue](https://feedback.bistudio.com/T181951) documents why combining actions can overwrite the validation result.

Packing is a separate `--action pack` run without `-wbSilent`. Its fresh nonempty PAK files and hashes are an observable output, not proof of correct game behavior. Load the mod and verify its intended behavior in game. If PS5 support is a project target, perform its configuration and console checks separately. No Workshop publishing action exists in these helpers.

## 5. AI workflow

The optional adapter speaks the pinned MCP 2025-06-18 stdio subset for initialization, ping, tool listing and tool calls. It is synchronous and not advertised as a general HTTP MCP gateway. Long tool calls use the configured compiler timeout. A compatible client must launch it or explicitly use an authorized SSH transport; no service is installed in ChatGPT automatically.

`host_doctor`, `api_search`, `project_read` and `compile_project` provide observations and validation. `repair_start` clones only the configured addon into a new session directory and runs its baseline. Only recognized compiler errors permit a repair. `repair_apply` accepts script content from the external client, validates all edit paths before mutation, writes a cumulative diff and re-runs the compiler. Three attempts are persisted across server restarts. A crashed/running, unknown, timed-out, blocked or exhausted session requires review rather than silently starting another repair cycle.

Review `changes.diff` and all reports before moving fixes to the source project. No model credentials are accepted, and no paid AI provider is called by the adapter. The local API lookup reads installed documentation; it neither bundles an engine API corpus nor asserts that the docs match the currently selected game build.

## 6. Phone jobs, evidence and recovery

The phone helper runs fixed commands through the existing OpenSSH client. `BatchMode=yes` prevents password prompting; set up the authorized connection outside this helper. Paths with spaces and shell metacharacters are quoted as arguments. The helper does not disable host-key checking.

`start` launches an independent worker and returns its job ID. The worker writes a final report even for a failed preflight. `status` distinguishes a final report, a different host boot, an absent worker and mere process presence. Process presence is not a compiler-progress claim. A rebooted unfinished job is not automatically repeated.

`download` streams a ZIP over SSH. It includes the report and its explicitly recorded logs and artifacts; unrelated profile/cache files are excluded. A new local filename is required. An interrupted download remains marked by the command's nonzero exit; inspect/remove that incomplete local file before a retry.

Back up the source through Git and retain local configuration and important evidence on storage outside the disposable host. Keep game installations and credentials outside source backups. On a replacement host, reinstall licensed tools, restore source/configuration, rerun the doctor and genuine controls, then resume new jobs. Test that procedure on the actual chosen host before claiming restart/recovery acceptance.

## 7. Updates and completion

For every game, Tools, Proton or driver change, repeat the valid/invalid/restored controls and editor/runtime checks. Record actual run time and total billed host/storage/traffic costs. Shut down or deallocate only the approved host resources when unused, accounting for disk charges that can continue while compute is stopped.

Complete the outstanding rows in `docs/STATUS.md`, review the branch through its pull request, and only then label a tested Linux release. License selection and Workshop publication remain explicit owner decisions. This document and the automated tests do not satisfy genuine host acceptance by themselves.
