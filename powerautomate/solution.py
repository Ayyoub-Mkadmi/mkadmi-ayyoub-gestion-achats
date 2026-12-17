"""Prepare an unmanaged solution, using the project initialized by PAC."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json,os,uuid,shutil,re
base=Path(__file__).resolve().parent
tools=base.parent/'.tools'
out=tools/'flow-src'
shutil.copytree(tools/'SmartProcureFlows/src/Other',out/'Other',dirs_exist_ok=True)
(out/'Workflows').mkdir(exist_ok=True)
def write_xml(path,node):
    ET.indent(node)
    ET.ElementTree(node).write(path,encoding='utf-8',xml_declaration=True)
def element(parent,key,text):
    ET.SubElement(parent,key).text=str(text)
manifest=out/'Other/Solution.xml'
custom=out/'Other/Customizations.xml'
s=ET.parse(manifest).getroot()
c=ET.parse(custom).getroot()
components=s.find('.//RootComponents')
references=ET.SubElement(c,'connectionreferences')
allrefs={}
custom_api=os.getenv('SP_CONNECTOR','shared_smartprocure')
if not re.fullmatch(r'shared_[a-zA-Z0-9_-]+',custom_api):
    raise ValueError('Expected connector API name')
site=os.getenv('SP_SITE','https://TENANT.sharepoint.com/sites/SmartProcure')
journal=os.getenv('SP_LIST','SPJournal')
support=os.getenv('SP_SUPPORT','support@example.invalid')
for name in ('Approval','Decision','Reminder'):
    title='SmartProcure - '+name
    guid=str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:smartprocure:flow:'+name))
    filename='SP'+name+'-'+guid.upper()+'.json'
    flow=json.loads((base/(name+'.json')).read_text(encoding='utf8'))
    flow['parameters']={k:{'defaultValue':{},'type':t} for k,t in [('$connections','Object'),('$authentication','SecureObject')]}
    refs={}
    def visit(node):
        if isinstance(node,list):
            for item in node:visit(item)
        if not isinstance(node,dict):return
        if node.get('type') in ('OpenApiConnection','OpenApiConnectionWebhook'):
            inputs=node['inputs']
            host=inputs['host']
            key=host['connectionName']
            logical='spr_'+key
            api=key
            if key=='shared_smartprocure':
                api=custom_api
                logical='spr_Manager' if name=='Approval' else 'spr_Reader'
                host['apiId']='/providers/Microsoft.PowerApps/apis/'+api
            params=inputs.get('parameters',{})
            if key=='shared_sharepointonline':
                params.update(dataset=site,table=journal)
            if params.get('emailMessage/To')=='support@example.invalid':
                params['emailMessage/To']=support
            inputs['authentication']="@parameters('$authentication')"
            refs[key]=dict(api=dict(name=api),connection=dict(connectionReferenceLogicalName=logical),runtimeSource='embedded')
            allrefs[logical]=host['apiId']
        for child in node.values():visit(child)
    visit(flow)
    payload={'properties':dict(connectionReferences=refs,definition=flow),'schemaVersion':'1.0.0.0'}
    (out/'Workflows'/filename).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
    wf=ET.Element('Workflow',WorkflowId='{'+guid+'}',Name=title)
    for k,v in dict(JsonFileName='/Workflows/'+filename,Type=1,Subprocess=0,Category=5,Mode=0,Scope=4,OnDemand=0,TriggerOnCreate=0,TriggerOnDelete=0,AsyncAutodelete=0,SyncWorkflowLogOnFailure=0,StateCode=0,StatusCode=1,RunAs=1,IsTransacted=1,IntroducedVersion='1.0.0.0',IsCustomizable=1,IsCustomProcessingStepAllowedForOtherPublishers=1,PrimaryEntity='none').items():
        element(wf,k,v)
    ET.SubElement(ET.SubElement(wf,'LocalizedNames'),'LocalizedName',languagecode='1033',description=title)
    write_xml(out/'Workflows'/(filename+'.data.xml'),wf)
    ET.SubElement(components,'RootComponent',type='29',id='{'+guid+'}',behavior='0')
for logical,api in allrefs.items():
    ref=ET.SubElement(references,'connectionreference',connectionreferencelogicalname=logical)
    for k,v in dict(connectionreferencedisplayname='SmartProcure '+logical[4:],connectorid=api,iscustomizable=1,statecode=0,statuscode=1).items():
        element(ref,k,v)
write_xml(manifest,s)
write_xml(custom,c)
