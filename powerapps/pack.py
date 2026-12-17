"""Convert SmartProcure controls to the PAC canvas create project layout."""
import json,shutil,yaml
from pathlib import Path
root=Path(__file__).resolve().parents[1]
source=root/'.tools/legacy'
out=root/'.tools/spfx'
out.mkdir(exist_ok=True,parents=True)
(out/'Src').mkdir(exist_ok=True)
for f in ('ControlTemplates.json','ComponentReferences.json','Src/Themes.json'):
    shutil.copyfile(source/f,out/f)
manifest=json.loads((source/'CanvasManifest.json').read_text(encoding='utf-8-sig'))
manifest['Properties'].update(DocumentLayoutScaleToFit=False,DocumentLayoutLockOrientation=False,DocumentLayoutWidth=360,DocumentLayoutHeight=640,DocumentLayoutOrientation='portrait')
manifest['ScreenOrder']='Accueil Liste Edition Detail Suppression Validation Achats'.split()
(out/'CanvasManifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
types={'Classic/Button':'button','Label':'label','Classic/TextInput':'text'}
for screen in manifest['ScreenOrder']:
    data=yaml.safe_load((root/'.tools/canvas/Src'/(screen+'.pa.yaml')).read_text(encoding='utf8'))['Screens'][screen]
    lines=[screen+' As screen:']
    def props(p,indent):
        for k,v in p.items():
            lines.append(' '*indent+k+': |-')
            lines.extend(' '*(indent+4)+line for line in v.splitlines())
    props(data['Properties'],4)
    for i,child in enumerate(data['Children']):
        name,c=next(iter(child.items()))
        lines.append('')
        lines.append('    '+name+' As '+types[c['Control'].split('@')[0]]+':')
        props(dict(c['Properties'],ZIndex='='+str(i+1)),8)
    (out/'Src'/(screen+'.fx.yaml')).write_text('\n'.join(lines)+'\n',encoding='utf8')
