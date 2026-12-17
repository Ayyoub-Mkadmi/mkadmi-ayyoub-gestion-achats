"""Add the PAC-built Canvas app to a private, unmanaged solution."""
from pathlib import Path
from datetime import datetime,timezone
import xml.etree.ElementTree as ET
import shutil,json
base=Path(__file__).resolve().parent
out=base.parent/'.tools/SmartProcureCanvas/src'
path=out/'CanvasApps'
path.mkdir(exist_ok=True)
name='spr_smartprocure_81001'
file=name+'_DocumentUri.msapp'
shutil.copyfile(base/'SmartProcure.msapp',path/file)
shutil.copyfile(base/'icon.png',path/(name+'_BackgroundImageUri'))
custom=out/'Other/Customizations.xml'
c=ET.parse(custom).getroot()
if c.find('CanvasApps') is None: ET.SubElement(c,'CanvasApps')
ET.ElementTree(c).write(custom,encoding='utf-8',xml_declaration=True)
manifest=out/'Other/Solution.xml'
s=ET.parse(manifest).getroot()
root=s.find('.//RootComponents')
if not root.findall('RootComponent'):
    ET.SubElement(root,'RootComponent',type='300',schemaName=name,behavior='0')
ET.indent(s)
ET.ElementTree(s).write(manifest,encoding='utf-8',xml_declaration=True)
app=ET.Element('CanvasApp')
tags=dict(primaryDeviceWidth='360',primaryDeviceHeight='640',supportsPortrait='true',supportsLandscape='true')
fields=dict(Name=name,AppVersion=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            Status='Ready',Tags=json.dumps(tags),IsCdsUpgraded=0,BackgroundColor='RGBA(8,111,105,1)',
            DisplayName='SmartProcure',Description='Gestion des demandes d’achat NAV 2018. Connexion de laboratoire à configurer.',
            AuthorizationReferences='[]',ConnectionReferences='{}',DatabaseReferences='{}',
            AppComponents='[]',AppComponentDependencies='[]',CanvasAppType=0,BypassConsent=0,
            AdminControlBypassConsent=0,IntroducedVersion='1.0',CdsDependencies='{"cdsdependencies":[]}',IsCustomizable=1,
            BackgroundImageUri='/CanvasApps/'+name+'_BackgroundImageUri',DocumentUri='/CanvasApps/'+file)
for k,v in fields.items():ET.SubElement(app,k).text=str(v)
ET.indent(app)
ET.ElementTree(app).write(path/(name+'.meta.xml'),encoding='utf-8',xml_declaration=True)


