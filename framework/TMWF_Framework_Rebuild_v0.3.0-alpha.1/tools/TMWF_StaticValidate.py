from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "Scripts" / "Game" / "TMWF"
WORKBENCH = ROOT / "Scripts" / "WorkbenchGame"
errors = []
warnings = []

def fail(msg): errors.append(msg)
def read(path): return path.read_text(encoding="utf-8")

# Project/dependency policy.
gproj = read(ROOT / "addon.gproj")
guids = re.findall(r'"([0-9A-F]{16})"', gproj)
if "58D0FB3206B6F859" not in guids: fail("Arma Reforger vanilla dependency is missing")
external = [g for g in guids if g not in {"C4BC27F3F44E3E43", "58D0FB3206B6F859"}]
if external: fail("Unexpected Core dependencies: " + ", ".join(external))

files = sorted(GAME.rglob("*.c"))
wb_files = sorted(WORKBENCH.rglob("*.c")) if WORKBENCH.exists() else []
if not files: fail("No Enforce game scripts found")

# Creator tag, duplicate type and custom-type closure checks.
type_rx = re.compile(r'\b(?:class|enum)\s+([A-Za-z_][A-Za-z0-9_]*)')
func_rx = re.compile(r'\btypedef\s+func\s+([A-Za-z_][A-Za-z0-9_]*)\s*;')
inv_rx = re.compile(r'\btypedef\s+ScriptInvokerBase<[^>]+>\s+([A-Za-z_][A-Za-z0-9_]*)\s*;')
declared = {}
all_game_text = "\n".join(read(p) for p in files)
for path in files + wb_files:
    text = read(path)
    for rx in (type_rx, func_rx, inv_rx):
        for name in rx.findall(text):
            if not name.startswith("TMWF_"):
                fail(f"{path.relative_to(ROOT)}: untagged type {name}")
            if name in declared:
                fail(f"Duplicate TMWF type {name}: {declared[name]} and {path.relative_to(ROOT)}")
            else:
                declared[name] = path.relative_to(ROOT)

code_for_tokens = re.sub(r'"(?:\\.|[^"\\])*"', '""', all_game_text)
custom_tokens = set(re.findall(r'\b(TMWF_[A-Za-z0-9_]+)', code_for_tokens))
unknown = sorted(custom_tokens - set(declared))
if unknown: fail("Undefined TMWF types/tokens: " + ", ".join(unknown))

# Clean-core and event policy.
for path in files:
    text = read(path)
    if re.search(r'\bmodded\s+class\b', text): fail(f"{path.relative_to(ROOT)}: modded class forbidden in clean core")
    if re.search(r'\bScriptInvoker\b(?!Base)', text): fail(f"{path.relative_to(ROOT)}: raw ScriptInvoker forbidden")
    if text.count("{") != text.count("}"): fail(f"{path.relative_to(ROOT)}: brace count mismatch")
for path in wb_files:
    text=read(path)
    if text.count("{") != text.count("}"): fail(f"{path.relative_to(ROOT)}: Workbench brace count mismatch")

# Version/manifest consistency.
version_text = read(GAME / "Core" / "TMWF_Version.c")
def const_int(name):
    m = re.search(rf'\b{name}\s*=\s*(\d+)', version_text)
    return int(m.group(1)) if m else None
for name in ["MAJOR","MINOR","PATCH","API","NETWORK_PROTOCOL","CONFIG_VERSION","SAVE_VERSION","SCENARIO_SPEC_VERSION","SCENARIO_PLAN_VERSION"]:
    if const_int(name) is None: fail(f"Missing version constant: {name}")
manifest = json.loads(read(ROOT / "TMWF_PROJECT_MANIFEST.json"))
checks = {
    "api": const_int("API"), "networkProtocol": const_int("NETWORK_PROTOCOL"),
    "configVersion": const_int("CONFIG_VERSION"), "saveVersion": const_int("SAVE_VERSION"),
    "scenarioSpecVersion": const_int("SCENARIO_SPEC_VERSION"), "scenarioPlanVersion": const_int("SCENARIO_PLAN_VERSION")
}
for key, value in checks.items():
    if manifest.get(key) != value: fail(f"Manifest mismatch for {key}: {manifest.get(key)} != {value}")
pre=re.search(r'PRERELEASE\s*=\s*"([^"]+)"',version_text)
expected_version=f"{const_int('MAJOR')}.{const_int('MINOR')}.{const_int('PATCH')}-"+(pre.group(1) if pre else "")
if manifest.get("version") != expected_version: fail(f"Manifest version mismatch: {manifest.get('version')} != {expected_version}")
if manifest.get("authoringLanguage") != "en": fail("Project authoring language must be English")
if manifest.get("engineValidated") is not False: fail("Alpha manifest must not claim engine validation")

# Config version and config-field references.
config_path = GAME / "Config" / "TMWF_FrameworkConfig.c"
config_text = read(config_path)
if "[BaseContainerProps(configRoot: true)" not in config_text: fail("Framework config is not a config root")
if f"BaseContainerVersion(version: {const_int('CONFIG_VERSION')})" not in config_text: fail("Config container version does not match TMWF_Version.CONFIG_VERSION")
config_fields = set(re.findall(r'\b(m_[A-Za-z0-9_]+)\s*(?:=|;)', config_text))
used_config_fields = set()
for path in files:
    used_config_fields |= set(re.findall(r'\bcfg\.(m_[A-Za-z0-9_]+)', read(path)))
missing_cfg = sorted(used_config_fields - config_fields)
if missing_cfg: fail("Referenced config fields are not declared: " + ", ".join(missing_cfg))

# Required files for every architectural layer.
required_names = {
"TMWF_FrameworkComponent.c","TMWF_ConfigService.c","TMWF_EventService.c","TMWF_NetworkService.c","TMWF_PlayerNetworkComponent.c",
"TMWF_PlayerSessionService.c","TMWF_GameModeBridgeService.c","TMWF_FactionService.c","TMWF_RoleService.c","TMWF_SquadService.c",
"TMWF_LoadoutService.c","TMWF_SpawnService.c","TMWF_ObjectiveService.c","TMWF_TerritoryService.c","TMWF_EconomyService.c",
"TMWF_ConstructionService.c","TMWF_VehicleService.c","TMWF_AIService.c","TMWF_DirectorService.c","TMWF_MedicalService.c",
"TMWF_ProgressionService.c","TMWF_PersistenceService.c","TMWF_AdminService.c","TMWF_AntiGriefService.c","TMWF_MapService.c",
"TMWF_ContentPackService.c","TMWF_UIService.c","TMWF_DiagnosticsService.c","TMWF_SecurityService.c","TMWF_GameplayModule.c",
"TMWF_ScenarioDirective.c","TMWF_ScenarioPlan.c","TMWF_ScenarioPlanParser.c","TMWF_ScenarioEntitySpawner.c","TMWF_ScenarioRuntimeService.c"
}
names = {p.name for p in files}
for name in sorted(required_names - names): fail("Missing required layer file: " + name)

# Service registration uniqueness/completeness.
component_text = read(GAME / "Core" / "TMWF_FrameworkComponent.c")
registered_classes = re.findall(r'Register\(new\s+(TMWF_[A-Za-z0-9_]+)\(', component_text)
if len(registered_classes) != len(set(registered_classes)): fail("FrameworkComponent registers a service/module class more than once")
required_services = {
"TMWF_EventService","TMWF_ConfigService","TMWF_SecurityService","TMWF_NetworkService","TMWF_PlayerSessionService","TMWF_GameModeBridgeService",
"TMWF_DiagnosticsService","TMWF_FactionService","TMWF_RoleService","TMWF_SquadService","TMWF_ProgressionService","TMWF_LoadoutService","TMWF_SpawnService",
"TMWF_ObjectiveService","TMWF_TerritoryService","TMWF_EconomyService","TMWF_ConstructionService","TMWF_VehicleService","TMWF_AIService","TMWF_DirectorService",
"TMWF_MedicalService","TMWF_PersistenceService","TMWF_AdminService","TMWF_AntiGriefService","TMWF_MapService","TMWF_ContentPackService","TMWF_ScenarioRuntimeService","TMWF_UIService"
}
missing_services = sorted(required_services - set(registered_classes))
if missing_services: fail("Unregistered services: " + ", ".join(missing_services))

# Service IDs should be unique among concrete service classes.
service_ids = {}
for path in files:
    text = read(path)
    if ": TMWF_Service" not in text: continue
    mclass = re.search(r'class\s+(TMWF_[A-Za-z0-9_]+)\s*:\s*TMWF_Service', text)
    mid = re.search(r'override\s+string\s+GetId\s*\(\)\s*\{\s*return\s+"([^"]+)"', text)
    if mclass and mid:
        sid=mid.group(1)
        if sid in service_ids: fail(f"Duplicate service id {sid}: {service_ids[sid]} and {mclass.group(1)}")
        service_ids[sid]=mclass.group(1)

# Core event/network/session/game mode invariants.
events_text = read(GAME / "Events" / "TMWF_EventService.c")
for token in ["FrameworkStateChanged","NetworkHandshakeResult","PlayerConnected","PlayerKilled","FactionChanged","ObjectiveStateChanged","ProgressionChanged","AntiGriefAction","NotificationQueued"]:
    if token not in events_text: fail("Missing event family: " + token)
network_text = read(GAME / "Network" / "TMWF_PlayerNetworkComponent.c")
for token in ["RplRcver.Server","RplRcver.Owner","Replication.FindOwner","network.AllowRequest(ownerIdentity)"]:
    if token not in network_text: fail("Network invariant missing: " + token)
handshake = re.search(r'RpcAsk_Handshake\s*\(([^)]*)\)', network_text)
if not handshake: fail("Handshake authority RPC missing")
elif "identity" in handshake.group(1).lower() or "playerid" in handshake.group(1).lower(): fail("Handshake must not trust client-supplied identity/player id")
if "Replication.INVALID_IDENTITY" in all_game_text: fail("Deprecated Replication.INVALID_IDENTITY found")

bridge_text = read(GAME / "GameMode" / "TMWF_GameModeBridgeService.c")
for token in ["GetOnPlayerConnected","GetOnPlayerRegistered","GetOnPlayerDisconnected","GetOnPlayerSpawned","GetOnPlayerKilled","SeedExistingPlayers"]:
    if token not in bridge_text: fail("GameMode bridge invariant missing: " + token)

# Prompt-authoring contract and release artifacts.
for rel in [
    "docs/ACCEPTANCE.md","docs/API.md","docs/ARCHITECTURE.md","docs/SECURITY.md","docs/PERSISTENCE.md","docs/RELEASE.md","docs/LOCALIZATION.md","Localization/TMWF_localization_seed.csv",
    "Authoring/schemas/TMWF_ScenarioSpec.schema.json","Authoring/prompts/TMWF_ScenarioAuthor_SystemPrompt.txt",
    "Authoring/catalogs/TMWF_AssetCatalog.template.json","Authoring/maps/TMWF_MapCatalog.template.json",
    "Authoring/adapters/ScenarioFrameworkMappings.json","tools/TMWF_ScenarioAuthor.py",
    "Scripts/WorkbenchGame/WorldEditor/TMWF_ScenarioPlanImportPlugin.c",
    "Scripts/WorkbenchGame/WorldEditor/TMWF_MapPointCapturePlugin.c",
    "Scripts/WorkbenchGame/ResourceManager/TMWF_AssetCatalogExportPlugin.c"
]:
    if not (ROOT/rel).exists(): fail("Missing project artifact: " + rel)
if not wb_files: fail("No Workbench helper plugin scripts found")

asset_template=json.loads(read(ROOT/"Authoring/catalogs/TMWF_AssetCatalog.template.json"))
for item in asset_template.get("assets",[]):
    if item.get("resourceName"):
        fail("Asset catalog template must not contain unverified ResourceNames: " + item.get("id", "<unknown>"))

example_plan=ROOT/"Authoring/examples/specs/night_raid.tmwfplan"
if not example_plan.exists(): fail("Missing generated example scenario plan")
elif not read(example_plan).startswith(f"TMWF_PLAN|{const_int('SCENARIO_PLAN_VERSION')}\n"):
    fail("Example scenario plan header does not match SCENARIO_PLAN_VERSION")

if errors:
    print("TMWF STATIC VALIDATION: FAILED")
    for e in errors: print(" -", e)
    sys.exit(1)

line_count = sum(len(read(p).splitlines()) for p in files)
print("TMWF STATIC VALIDATION: PASSED")
print("Game script files:", len(files))
print("Workbench plugin files:", len(wb_files))
print("Game script lines:", line_count)
print("Declared TMWF types:", len(declared))
print("Registered services:", len(required_services))
print("Core dependency policy: vanilla only")
print("Creator tag/type closure: passed")
print("Config/version consistency: passed")
print("Network authority invariants: passed")
print("Architecture layer presence: passed")
print("Engine validation claimed: no")
