import json
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'Scripts/Game/TMWF'
class TMWFProjectTests(unittest.TestCase):
    def test_manifest_not_engine_validated(self):
        m=json.loads((ROOT/'TMWF_PROJECT_MANIFEST.json').read_text())
        self.assertFalse(m['engineValidated'])
    def test_vanilla_dependency(self):
        g=(ROOT/'addon.gproj').read_text()
        self.assertIn('58D0FB3206B6F859',g)
    def test_no_modded_class(self):
        for p in SRC.rglob('*.c'):
            self.assertNotRegex(p.read_text(),r'\bmodded\s+class\b',str(p))
    def test_all_tmwf_types_are_prefixed(self):
        rx=re.compile(r'\b(?:class|enum)\s+([A-Za-z_]\w*)')
        for p in SRC.rglob('*.c'):
            for name in rx.findall(p.read_text()):
                self.assertTrue(name.startswith('TMWF_'),f'{p}: {name}')
    def test_acceptance_keeps_engine_gates_open(self):
        text=(ROOT/'docs/ROADMAP.md').read_text()
        self.assertIn('[ ] Workbench game-script compile',text)
        self.assertIn('[ ] PS5/Xbox/PC crossplay',text)
if __name__=='__main__': unittest.main()
