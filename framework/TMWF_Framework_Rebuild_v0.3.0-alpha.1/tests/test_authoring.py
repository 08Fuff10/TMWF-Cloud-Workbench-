import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT/'tools'/'authoring'))

from tmwf_authoring.catalog import import_asset_candidates, import_map_points
from tmwf_authoring.compiler import compile_prompt
from tmwf_authoring.patcher import apply_natural_patch
from tmwf_authoring.planner import build_plan
from tmwf_authoring.resolver import load_catalogs, resolve_spec
from tmwf_authoring.translator import build_scenario_framework_manifest
from tmwf_authoring.validator import validate_spec

PROMPT=(ROOT/'Authoring/examples/prompts/night_raid.txt').read_text(encoding='utf-8')
TEMPLATES=ROOT/'Authoring/templates'
ASSET=ROOT/'Authoring/catalogs/TMWF_AssetCatalog.template.json'
MAP=ROOT/'Authoring/maps/TMWF_MapCatalog.template.json'

class TMWFAuthoringTests(unittest.TestCase):
    def make_spec(self):
        return compile_prompt(PROMPT,TEMPLATES,None)

    def test_prompt_compiles_expected_mission(self):
        spec=self.make_spec()
        self.assertTrue(validate_spec(spec).ok)
        self.assertEqual(spec['players']['max'],6)
        self.assertEqual(spec['scenario']['map'],'everon')
        self.assertEqual(spec['difficulty']['preset'],'hard')
        self.assertEqual(spec['players']['respawn']['mode'],'disabled')
        self.assertTrue(spec['rules']['medicRequired'])
        self.assertEqual(spec['rules']['logisticsPreset'],'scarce')
        self.assertEqual([x['type'] for x in spec['objectives']],['destroy','rescue'])
        self.assertEqual(spec['encounters'][0]['groups'],2)
        self.assertEqual(spec['encounters'][0]['vehicles'],2)

    def test_objective_cycle_is_rejected(self):
        spec=self.make_spec()
        spec['objectives'][0]['requires']=[spec['objectives'][1]['id']]
        spec['objectives'][1]['requires']=[spec['objectives'][0]['id']]
        result=validate_spec(spec)
        self.assertFalse(result.ok)
        self.assertTrue(any('cycle' in e.lower() for e in result.errors))

    def test_natural_patch_can_make_scenario_harder(self):
        spec=self.make_spec()
        patched=apply_natural_patch(spec,'Make the mission harder and disable respawn.')
        self.assertEqual(patched['difficulty']['preset'],'hard')
        self.assertEqual(patched['players']['respawn']['mode'],'disabled')

    def test_plan_keeps_unverified_assets_unresolved(self):
        spec=self.make_spec()
        resolution=resolve_spec(spec,load_catalogs([ASSET]),load_catalogs([MAP]))
        plan=build_plan(spec,resolution)
        text=plan.to_text()
        self.assertTrue(text.startswith('TMWF_PLAN|1\n'))
        self.assertIn('UNRESOLVED_ASSET',text)
        self.assertIn('|players|AVAILABLE',text)
        self.assertGreaterEqual(len(plan.warnings),2)

    def test_template_catalog_contains_no_fake_resource_names(self):
        data=json.loads(ASSET.read_text(encoding='utf-8'))
        self.assertTrue(data['assets'])
        self.assertTrue(all(not item.get('resourceName') for item in data['assets']))

    def test_scenario_framework_manifest_is_explicit_engine_gate(self):
        manifest=build_scenario_framework_manifest(self.make_spec())
        self.assertTrue(manifest['hostWorldRequired'])
        self.assertIn('Workbench',manifest['engineGate'])
        self.assertEqual(manifest['verifiedConceptClasses']['taskLayer'],'SCR_ScenarioFrameworkLayerTask')

    def test_workbench_candidate_importers(self):
        with tempfile.TemporaryDirectory() as td:
            td=Path(td)
            asset_tsv=td/'assets.tsv'
            asset_tsv.write_text('objective.radio_station|objective_prop|vanilla|{ABC}Prefabs/Test.et|$ArmaReforger:Prefabs/Test.et\n',encoding='utf-8')
            asset_catalog=td/'assets.json'
            report=import_asset_candidates(asset_tsv,asset_catalog)
            self.assertEqual(report['imported'],1)
            asset=json.loads(asset_catalog.read_text(encoding='utf-8'))['assets'][0]
            self.assertTrue(asset['enabled'])
            self.assertEqual(asset['resourceName'],'{ABC}Prefabs/Test.et')

            point_tsv=td/'points.tsv'
            point_tsv.write_text('fob_alpha|spawn|1,2,3\n',encoding='utf-8')
            map_catalog=td/'maps.json'
            report=import_map_points(point_tsv,map_catalog,'everon',display_name='Everon')
            self.assertEqual(report['imported'],1)
            point=json.loads(map_catalog.read_text(encoding='utf-8'))['maps'][0]['points'][0]
            self.assertEqual(point['coordinates'],[1.0,2.0,3.0])

if __name__=='__main__': unittest.main()
