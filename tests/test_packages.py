"""Structural checks for locally built packages. Studio validation is separate."""
import json, unittest, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parents[1]

class Packages(unittest.TestCase):
    def test_canvas(self):
        with zipfile.ZipFile(root/'powerapps/SmartProcure.msapp') as z:
            self.assertIsNone(z.testzip())
            screens={}
            for path in z.namelist():
                if path.startswith('Controls/'):
                    control=json.loads(z.read(path).decode('utf-8-sig'))['TopParent']
                    screens[control['Name']]=control
            self.assertEqual(set(screens),set('Accueil Liste Detail Edition Suppression Validation Achats'.split()))
            self.assertEqual(sum(len(x['Children']) for x in screens.values()),53)
            self.assertIn('SmartProcure.Browse()',json.dumps(screens['Accueil']))
            self.assertIn('SmartProcure.RemoveDraft',json.dumps(screens['Suppression']))
    def test_flows(self):
        with zipfile.ZipFile(root/'powerautomate/SmartProcureFlows.zip') as z:
            self.assertIsNone(z.testzip())
            doc=ET.fromstring(z.read('customizations.xml'))
            flows=doc.findall('.//Workflow')
            self.assertEqual(len(flows),3)
            refs={x.get('connectionreferencelogicalname') for x in doc.findall('.//connectionreference')}
            self.assertEqual(len(refs),5)
            for flow in flows:
                self.assertEqual(flow.findtext('StateCode'),'0')
                props=json.loads(z.read(flow.findtext('JsonFileName').lstrip('/')))['properties']
                self.assertIn('Catch',props['definition']['actions'])
                for key,ref in props['connectionReferences'].items():
                    self.assertIn(ref['connection']['connectionReferenceLogicalName'],refs)
                    if key=='shared_smartprocure':
                        self.assertEqual(ref['api']['name'],key)
if __name__=='__main__':unittest.main()
