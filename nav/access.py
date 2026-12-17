from pathlib import Path
from xml.etree import ElementTree as ET
import csv,re
base=Path(__file__).parent
root=ET.Element('PermissionSets')
for row in csv.DictReader((base/'permissions.csv').open(encoding='utf-8-sig')):
    role=row['Role']
    node=ET.SubElement(root,'PermissionSet',RoleID=role,RoleName='SmartProcure '+role)
    for key,value in row.items():
        match=re.fullmatch('(TableData|Codeunit|Report|Page)([0-9]+)',key)
        if not match or not value:continue
        kind,num=match.groups()
        p=ET.SubElement(node,'Permission')
        ET.SubElement(p,'ObjectID').text=num
        ET.SubElement(p,'ObjectType').text=kind
        for letter,right in zip('RIMDX',['Read','Insert','Modify','Delete','Execute']):
            ET.SubElement(p,right+'Permission').text='Yes' if letter in value else 'No'
        ET.SubElement(p,'SecurityFilter')
ET.indent(root)
ET.ElementTree(root).write(base/'access/Permissions.xml',encoding='utf-8',xml_declaration=True)

