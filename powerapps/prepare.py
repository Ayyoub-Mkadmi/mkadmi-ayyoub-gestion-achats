"""Build Src files for the PAC SourceCode layout. Requires PyYAML."""
import yaml
from pathlib import Path
base=Path(__file__).parent
out=base.parent/'.tools/canvas/Src'
out.mkdir(exist_ok=True,parents=True)
fx=(base/'README.md').read_text(encoding='utf-8-sig').split('```')
hooks=dict(zip(['Accueil','Edition','Validation'],[fx[i].strip() for i in (1,3,5)]))
hooks['Liste']='Set(gPage, 0); Reset(ListeRecherche)'
def save(name,data):
    (out/(name+'.pa.yaml')).write_text(yaml.safe_dump(data,allow_unicode=True,sort_keys=False,width=2000),encoding='utf8')
save('App',{'App':{'Properties':{'StartScreen':'=Accueil'}}})
for path in base.glob('*.yaml'):
    controls=yaml.safe_load(path.read_text(encoding='utf-8-sig'))
    props={'Fill':'=Color.White'}
    if path.stem in hooks: props['OnVisible']='='+hooks[path.stem]
    save(path.stem,{'Screens':{path.stem:{'Properties':props,'Children':controls}}})

