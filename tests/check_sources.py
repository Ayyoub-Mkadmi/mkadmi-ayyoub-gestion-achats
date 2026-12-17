import csv,json,unittest,xml.etree.ElementTree as ET
from pathlib import Path
import yaml
root=Path(__file__).resolve().parents[1]
class Sources(unittest.TestCase):
    def test_screen_names(self):
        controls=set()
        screens=list((root/'powerapps').glob('*.yaml'))
        self.assertEqual(len(screens),7)
        for screen in screens:
            for entry in yaml.safe_load(screen.read_text(encoding='utf-8-sig')):
                name=next(iter(entry))
                self.assertNotIn(name,controls)
                controls.add(name)
                self.assertTrue(all(v.startswith('=') for v in entry[name]['Properties'].values()))
    def test_scopes(self):
        def check(actions):
            for item in actions.values():
                self.assertTrue(set(item.get('runAfter',{}))<=set(actions))
                check(item.get('actions',{}))
                check(item.get('else',{}).get('actions',{}))
        for name in ('Approval','Decision','Reminder'):
            data=json.loads((root/'powerautomate'/(name+'.json')).read_text(encoding='utf8'))
            check(data['actions'])
            self.assertIn('Failed',data['actions']['Catch']['runAfter']['Try'])
    def test_csv(self):
        with (root/'tests/scenarios.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),6)
        for r in rows:self.assertEqual(int(r['Amount']),int(r['Qty'])*int(r['UnitCost']))
        self.assertEqual(sum(int(r['Amount']) for r in rows if r['Stage'] in ('Ordered','Completed')),480)
    def test_access(self):
        roles=ET.parse(root/'nav/access/Permissions.xml').getroot()
        self.assertEqual(len(roles),5)
        self.assertEqual(len(roles.findall('.//Permission')),18)
    def test_contract(self):
        api=json.loads((root/'powerapps/SmartProcure.swagger.json').read_text(encoding='utf-8-sig'))
        self.assertEqual({x['operationId'] for path in api['paths'].values() for x in path.values()},{'CreateDraft','Browse','Change','RemoveDraft'})
if __name__=='__main__':unittest.main()
