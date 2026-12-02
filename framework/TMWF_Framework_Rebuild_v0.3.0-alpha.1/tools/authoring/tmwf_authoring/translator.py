from __future__ import annotations

from typing import Any

# These names are intentionally limited to documented Scenario Framework concepts.
# The translator does not invent prefab ResourceNames or assume a specific host-world hierarchy.
SCENARIO_FRAMEWORK_CLASSES = {
    "taskLayer": "SCR_ScenarioFrameworkLayerTask",
    "taskSlot": "SCR_ScenarioFrameworkSlotTask",
    "spawnAction": "SCR_ScenarioFrameworkActionSpawnObjects",
}


def build_scenario_framework_manifest(spec: dict[str, Any]) -> dict[str, Any]:
    objectives = []
    for index, obj in enumerate(spec.get("objectives", [])):
        objectives.append({
            "id": obj["id"],
            "order": index,
            "type": obj.get("type", "custom"),
            "title": obj.get("title", obj["id"]),
            "requires": list(obj.get("requires", [])),
            "adapterIntent": "task",
            "recommendedContainerClass": SCENARIO_FRAMEWORK_CLASSES["taskLayer"],
            "targetAsset": (obj.get("target") or {}).get("asset", "") if isinstance(obj.get("target"), dict) else "",
            "location": obj.get("location", {}),
        })
    encounters = []
    for enc in spec.get("encounters", []):
        encounters.append({
            "id": enc["id"],
            "adapterIntent": "spawn_sequence",
            "recommendedSpawnActionClass": SCENARIO_FRAMEWORK_CLASSES["spawnAction"],
            "requires": list(enc.get("requires", [])),
            "groups": enc.get("groups", 0),
            "vehicles": enc.get("vehicles", 0),
            "spawn": enc.get("spawn", {}),
        })
    return {
        "format": "TMWF_ScenarioFrameworkAdapterManifest",
        "version": 1,
        "scenarioId": spec.get("scenario", {}).get("id", ""),
        "map": spec.get("scenario", {}).get("map", ""),
        "hostWorldRequired": True,
        "engineGate": "Workbench must validate the host world, Scenario Framework prefab hierarchy, component placement, and task behavior.",
        "verifiedConceptClasses": SCENARIO_FRAMEWORK_CLASSES,
        "objectives": objectives,
        "encounters": encounters,
    }
