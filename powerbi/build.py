"""Generate a Power BI project from the fictional CSV snapshot."""
import csv,json
from pathlib import Path
root=Path(__file__).parent
rows=list(csv.DictReader((root.parent/'tests/scenarios.csv').open(encoding='utf-8-sig')))
def save(path,data,schema=None):
    p=root/path
    p.parent.mkdir(parents=True,exist_ok=True)
    if schema:data={'$schema':'https://developer.microsoft.com/json-schemas/fabric/'+schema+'/schema.json',**data}
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

report='SmartProcure.Report/'
model='SmartProcure.SemanticModel/'
save('SmartProcure.pbip',{'version':'1.0','artifacts':[{'report':{'path':report[:-1]}}],'settings':{'enableAutoRecovery':True}},'pbip/pbipProperties/1.0.0')
save(report+'definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../'+model[:-1]}}},'item/report/definitionProperties/2.0.0')
save(model+'definition.pbism',{'version':'1.0','settings':{}},'item/semanticModel/definitionProperties/1.0.0')
types={'Qty':'int64','UnitCost':'double','Amount':'double','CreatedOn':'dateTime','DueOn':'dateTime'}
def mvalue(k,v):
    if not v:return 'null'
    if types.get(k)=='dateTime':return '#datetime('+','.join(str(int(x)) for x in v.split('-'))+',0,0,0)'
    return v if k in types else json.dumps(v)
def arr(items):return '{'+','.join(items)+'}'
mtypes={'int64':'Int64.Type','double':'number','dateTime':'nullable datetime'}
source='#table(type table ['+','.join(k+' = '+mtypes.get(types.get(k),'nullable text') for k in rows[0])+']'+','+arr(arr(mvalue(k,v) for k,v in row.items()) for row in rows)+')'
cols=[dict(name=k,dataType=types.get(k,'string'),sourceColumn=k) for k in rows[0]]
measures=[]
for line in (root/'README.md').read_text(encoding='utf-8-sig').split('```dax')[1].split('```')[0].strip().splitlines():
    n,expr=line.split(' = ',1)
    measures.append(dict(name=n,expression=expr,formatString='0.0%' if n=='Taux de refus' else '#,0.##'))
table=dict(name='Demandes',columns=cols,measures=measures,partitions=[dict(name='Snapshot',mode='import',source=dict(type='m',expression=source))])
save(model+'model.bim',dict(compatibilityLevel=1567,model=dict(culture='fr-FR',tables=[table],defaultPowerBIDataSourceVersion='powerBI_V3')))
base=report+'definition/'
def part(path,data,schema,version='1.0.0'):
    save(base+path+'.json',data,'item/report/definition/'+schema+'/'+version)
part('version',{'version':'2.0.0'},'versionMetadata')
part('report',{'themeCollection':{'baseTheme':{'name':'CY24SU06','reportVersionAtImport':'5.55','type':'SharedResources'}}},'report','2.0.0')
pid='00000000000000000001'
part('pages/pages',{'pageOrder':[pid],'activePageName':pid},'pagesMetadata')
page='pages/'+pid+'/'
part(page+'page',dict(name=pid,displayName='SmartProcure • Achats',displayOption='FitToPage',width=1280,height=720),'page','2.0.0')
def field(name):
    kind='Column' if name in rows[0] else 'Measure'
    return dict(field={kind:dict(Expression={'SourceRef':{'Entity':'Demandes'}},Property=name)},queryRef='Demandes.'+name)
def visual(i,kind,x,y,w,h,**roles):
    vid=str(100+i).zfill(20)
    query={'queryState':{r:{'projections':[field(v) for v in fields]} for r,fields in roles.items()}}
    part(page+'visuals/'+vid+'/visual',dict(name=vid,position=dict(x=x,y=y,z=i,width=w,height=h,tabOrder=i),visual=dict(visualType=kind,query=query)),'visualContainer','2.1.0')
for i,m in enumerate(measures):visual(i,'card',15+250*i,16,242,136,Values=[m['name']])
visual(5,'clusteredBarChart',15,165,640,300,Category=['Stage'],Y=['Demandes totales'])
visual(6,'clusteredColumnChart',670,165,590,300,Category=['ManagerId'],Y=['Engagements','En attente'])
visual(7,'tableEx',15,480,1245,220,Values=['RequestId','Stage','ItemNo','VendorNo','DueOn','OrderNo'])


