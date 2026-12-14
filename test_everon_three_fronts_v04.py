"""Offline contract checks for Everon Three Fronts, not an engine test."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent / "scenarios" / "everon-three-fronts"

def load(version):
    return json.loads((ROOT / f"Everon_Three_Fronts_v{version}.authoring.json").read_text(encoding="utf-8"))

class EveronThreeFrontsContractTests(unittest.TestCase):
    def setUp(self):
        self.spec = load("0.4")
        self.old = load("0.3")

    def test_all_checklist_areas(self):
        expected = set("world factions infrastructure spawn inventory vehicles ai capture construction logistics medical progression communications tasks rules ui admin network persistence performance dependencies technical quality".split())
        self.assertEqual(set(self.spec["checklistCoverage"]), expected)
        for paths in self.spec["checklistCoverage"].values():
            for section in paths.split("/"):
                self.assertIn(section, self.spec)

    def test_existing_map_anchors_preserved(self):
        for key in ("hqs", "sectors", "distancesStraightLineM"):
            self.assertEqual(self.spec[key], self.old[key])
        self.assertEqual(len(self.spec["hqs"]), 3)
        self.assertEqual(len(self.spec["sectors"]), 4)
        ids = [x["id"] for x in self.spec["hqs"] + self.spec["sectors"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual({x["faction"] for x in self.spec["hqs"]}, {"EDF", "US", "RU"})

    def test_match_contract(self):
        match = self.spec["match"]
        self.assertEqual((match["players"], match["playersPerFaction"], match["durationSeconds"], match["respawnSeconds"]), (18, 6, 2700, 20))
        self.assertEqual(match["players"], len(self.spec["hqs"]) * match["playersPerFaction"])
        sector = self.spec["sectorDefaults"]
        self.assertIsNone(sector["initialOwner"])
        self.assertEqual((sector["claimSeconds"], sector["pointsPerTick"], sector["tickSeconds"]), (45, 1, 30))
        self.assertFalse(self.spec["hqDefaults"]["capturable"])

    def test_supply_disabled_without_service_gates(self):
        self.assertFalse(self.spec["match"]["supplyEnabled"])
        logistics = self.spec["logistics"]
        for key in ("enabled", "supplyProduction", "deliveryTasks", "supplyLines", "radioRelayGates"):
            self.assertFalse(logistics[key])
        for key in ("vehicleSpawnCost", "respawnCost", "arsenalCost", "constructionCost", "serviceCost"):
            self.assertEqual(logistics[key], 0)
        self.assertTrue(self.spec["hqDefaults"]["service"]["refuel"])
        self.assertTrue(self.spec["hqDefaults"]["service"]["rearm"])
        self.assertTrue(self.spec["hqDefaults"]["service"]["repair"])

    def test_support_xp_only(self):
        rank = self.spec["rank"]
        self.assertEqual([rank[k] for k in ("healingXP", "completedBuildPoolXP", "captureXP", "killXP", "otherXP")], [10, 10, 25, 0, 0])
        self.assertEqual(rank["thresholds"], [0, 30, 75, 150])
        self.assertTrue(rank["awardHealOncePerEpisode"])
        self.assertTrue(rank["captureXPOncePerPlayerSectorRound"])

    def test_coalition_keeps_separate_teams(self):
        c = self.spec["coalition"]
        self.assertEqual([c[k] for k in ("earliestProposalSeconds", "voteSeconds", "maxActive", "durationSeconds", "minimumEligiblePerParty")], [300, 60, 1, 600, 2])
        for key in ("mergeOwnership", "mergeScores", "hqAccessShared", "sharedSpawn", "sharedArsenal"):
            self.assertFalse(c[key])
        self.assertTrue(c["disconnectDoesNotChangeDenominator"])

    def test_construction_and_movement_preserved(self):
        c, m = self.spec["construction"], self.spec["movement"]
        self.assertEqual(c["workPerShovelActionMultiplier"], 2)
        self.assertEqual(c["maxActiveBuiltObjectsPerSector"], 2)
        self.assertTrue(c["requireSupport"] and c["rejectIntersections"] and c["keepAccessClear"])
        self.assertEqual(m["backpackAndContentsMovementWeightMultiplier"], 0)
        self.assertEqual(m["backpackAndContentsSprintEnduranceWeightMultiplier"], 0)
        self.assertTrue(m["preserveCapacity"] and m["preserveInjurySlowdown"] and m["preserveOtherEquipmentWeight"])

    def test_symmetric_vehicle_gating_and_caps(self):
        self.assertEqual(self.spec["vehiclePoolPerFaction"], self.old["vehiclePoolPerFaction"])
        v = self.spec["vehicles"]
        self.assertTrue(v["allFactionGate"])
        self.assertEqual(set(v["profiles"]["infantry"]), {"utility_transport"})
        self.assertEqual(set(v["profiles"]["armor"]), {"utility_transport", "ifv", "mbt"})
        self.assertTrue(all(x is None for x in v["bindings"].values()))
        self.assertEqual(sum(x["count"] for x in self.spec["vehiclePoolPerFaction"]) * 3, self.spec["performance"]["maxActiveVehicles"])

    def test_optional_ai_guard_count_consistent(self):
        ai = self.spec["ai"]
        self.assertFalse(ai["defaultEnabled"])
        profile = ai["testProfile"]
        self.assertEqual(len(profile["composition"]) * profile["groupsPerFaction"], profile["guardCountPerFaction"])
        self.assertEqual(profile["guardCountPerFaction"] * 3, profile["maxActiveGuardsTotal"])
        self.assertFalse(profile["canCapture"])
        self.assertTrue(profile["coalitionReclassificationRequired"])

    def test_late_join_markers_and_reset(self):
        self.assertEqual(self.spec["ui"]["publicMarkerCount"], len(self.spec["hqs"]) + len(self.spec["sectors"]))
        self.assertTrue(self.spec["network"]["joinInProgressSnapshot"])
        self.assertEqual(self.spec["network"]["authority"], "server")
        self.assertFalse(self.spec["persistence"]["enabled"])
        self.assertIn("coalition", self.spec["persistence"]["reset"])
        self.assertIn("score", self.spec["persistence"]["reset"])

    def test_no_false_engine_readiness(self):
        self.assertFalse(self.spec["engineImportable"])
        self.assertFalse(self.spec["technical"]["workbenchImportable"])
        self.assertFalse(self.spec["validation"]["engineTestsRun"])
        self.assertFalse(self.spec["validation"]["releaseReady"])
        self.assertIsNone(self.spec["environment"]["worldResource"])
        self.assertTrue(self.spec["dependencies"]["noGuessedResourceGUIDs"])

if __name__ == "__main__":
    unittest.main()
