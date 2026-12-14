"""Offline authoring-data checks, not Workbench or RHS prefab validation."""

import json
from pathlib import Path
import unittest


AUTHORING_PATH = Path(__file__).with_name("Everon_Three_Fronts_v0.3.authoring.json")


def enabled_classes(authoring, profile, bindings):
    """Model the declared gates; bindings maps each class to verified factions."""
    if profile not in {"infantry", "armor"}:
        raise ValueError(f"Unknown playtest profile: {profile}")
    factions = {hq["faction"] for hq in authoring["hqs"]}
    enabled = set()
    for vehicle in authoring["vehiclePoolPerFaction"]:
        vehicle_id = vehicle["id"]
        gate = vehicle["enabledWhen"]
        if gate == "verified_rhs_resource":
            profile_allows = True
        elif gate == "armor_profile_and_verified_rhs_resource":
            profile_allows = profile == "armor"
        else:
            raise ValueError(f"Unknown vehicle gate: {gate}")
        if profile_allows and factions <= bindings.get(vehicle_id, set()):
            enabled.add(vehicle_id)
    return enabled


class VehicleProfileTests(unittest.TestCase):
    def setUp(self):
        self.authoring = json.loads(AUTHORING_PATH.read_text(encoding="utf-8"))
        self.factions = {"EDF", "US", "RU"}
        self.all_verified = {
            vehicle_id: self.factions.copy()
            for vehicle_id in ("utility_transport", "ifv", "mbt")
        }

    def test_no_verified_bindings_disable_all_classes(self):
        self.assertEqual(enabled_classes(self.authoring, "armor", {}), set())

    def test_infantry_allows_only_verified_transports(self):
        self.assertEqual(
            enabled_classes(self.authoring, "infantry", self.all_verified),
            {"utility_transport"},
        )

    def test_armor_allows_all_verified_classes(self):
        self.assertEqual(
            enabled_classes(self.authoring, "armor", self.all_verified),
            {"utility_transport", "ifv", "mbt"},
        )

    def test_ifv_is_disabled_globally_if_one_faction_lacks_a_binding(self):
        self.all_verified["ifv"].remove("EDF")
        self.assertEqual(
            enabled_classes(self.authoring, "armor", self.all_verified),
            {"utility_transport", "mbt"},
        )
