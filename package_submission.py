"""Package only committed project files and four explicitly named NAV extensions."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
import subprocess, sys

root = Path(__file__).resolve().parent
def git(*args):
    return subprocess.check_output(['git', *args], cwd=root)

if git('status', '--porcelain', '--untracked-files=no'):
    sys.exit('Commit source changes first.')
out = Path(sys.argv[1]).resolve()
files = git('ls-tree', '-rz', '--name-only', 'HEAD').decode().strip('\0').split('\0')
apps = ['.tools/'+x+'.app' for x in ('SmartProcure','SPAccess','SPServices','SPDemo')]
for name in files:
    if any(part.lower().startswith(('.env','.tools')) for part in Path(name).parts) or name.lower().endswith(('.pem','.pfx','.key','.flf','actors.json','.log')):
        sys.exit('Private file rejected')
data = {name:git('show','HEAD:'+name) for name in files}
for name in apps:
    data[name]=(root/name).read_bytes()
    if not data[name].startswith(b'NAVX'):
        sys.exit('Unexpected package format')
data['LIRE-MOI.txt']=('SmartProcure | Ayyoub Mkadmi\nhttps://github.com/Ayyoub-Mkadmi/mkadmi-ayyoub-gestion-achats\nVersion '+git('rev-parse','HEAD').decode().strip()+
    '\n\nCommencer par README.md puis rapport/SmartProcure.pdf et presentation/SmartProcure.pdf.\n'
    'Les quatre extensions NAV 2018 sont dans .tools. Suivre nav/README.md pour leur installation.\n'
    'Consulter docs/recette-integration.md pour les résultats et les limites du déploiement.\n').encode('utf-8-sig')
data['SHA256SUMS.txt']=''.join(f'{sha256(v).hexdigest()}  {k}\n' for k,v in data.items()).encode()
with ZipFile(out,'x',compression=ZIP_DEFLATED) as z:
    for name,content in data.items():
        z.writestr(name,content)
with ZipFile(out) as z:
    if z.testzip() or any(z.read(k)!=v for k,v in data.items()):
        sys.exit('Archive verification failed')
print(out,len(data),sha256(out.read_bytes()).hexdigest())
