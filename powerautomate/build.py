"""Generate workflow definition templates. Connection references are tenant-specific."""
import json
from pathlib import Path

def connector(ref,op,args,after=None):
    return dict(type='OpenApiConnection',inputs=dict(host=dict(apiId='/providers/Microsoft.PowerApps/apis/'+ref,connectionName=ref,operationId=op),parameters=args),runAfter=after or {})
def done(name):return {name:['Succeeded']}
def mail(to,subject,body,after=None):
    return connector('shared_office365','SendEmailV2',{'emailMessage/To':to,'emailMessage/Subject':subject,'emailMessage/Body':body},after)

sp='shared_smartprocure'
row="items('EachRequest')"
def prop(name):return row+"?['"+name+"']"
def token(name):return '@{'+prop(name)+'}'
day="formatDateTime(convertTimeZone(utcNow(),'UTC','W. Central Africa Standard Time'),'yyyy-MM-dd')"
for name in ('Approval','Decision','Reminder'):
    stage=prop('Stage')
    freq,interval=('Day',1) if name=='Reminder' else ('Minute',5)
    cond={'Approval':f"equals({stage},'PendingApproval')",
          'Decision':f"contains(createArray('Approved','Rejected','Ordered','Completed'),{stage})",
          'Reminder':f"and(equals({stage},'PendingApproval'),less(coalesce({prop('DueOn')},'9999-12-31'),{day}))"}[name]
    title="SmartProcure "+token('RequestId')+" • "+token('Stage')
    if name=='Approval':
        params={'approvalType':'Basic','WebhookApprovalCreationInput/title':title,
                'WebhookApprovalCreationInput/assignedTo':'@'+prop('ManagerEmail'),
                'WebhookApprovalCreationInput/details':'Article '+token('ItemNo')+' / '+token('Qty')+' / '+token('Amount')+' LCY. '+token('Purpose')}
        ask=connector('shared_approvals','StartAndWaitForAnApproval',params)
        ask.update(type='OpenApiConnectionWebhook',limit={'timeout':'P3D'})
        def change(value):
            args={'RequestId':'@'+prop('RequestId'),'If-Match':'@'+prop('Version'),'body/Stage':value}
            if value=='Rejected':args['body/Reason']="@take(if(empty(first(body('Ask')?['responses'])?['comments']),'Refus du responsable',first(body('Ask')?['responses'])?['comments']),100)"
            return connector(sp,'Change',args)
        decision=dict(type='If',expression="@equals(body('Ask')?['outcome'],'Approve')",actions={'Approve':change('Approved')},runAfter=done('Ask'))
        decision['else']={'actions':{'Reject':change('Rejected')}}
        work={'Ask':ask,'Decide':decision}
    elif name=='Decision':
        work={'Send':mail('@'+prop('OwnerEmail'),title,'État de votre demande '+token('RequestId')+' : '+token('Stage')+'. Consultez SmartProcure pour le détail.')}
    else:
        work={'Send':mail('@'+prop('ManagerEmail'),'Relance '+title,'Échéance dépassée depuis le '+token('DueOn')+'. Merci de traiter la demande.')}
    key="concat('"+name+"-',"+prop('RequestId')+",'-',"+(day if name=='Reminder' else stage)+")"
    site={'dataset':'https://TENANT.sharepoint.com/sites/SmartProcure','table':'SPJournal'}
    lookup=connector('shared_sharepointonline','GetItems',{**site,'$filter':"Title eq '@{"+key+"}'",'$top':1})
    work['Log']=connector('shared_sharepointonline','PostItem',{**site,'item/Title':'@'+key},done('Decide' if name=='Approval' else 'Send'))
    work['Count']=dict(type='IncrementVariable',inputs={'name':'Processed','value':1},runAfter=done('Log'))
    fresh=dict(type='If',expression="@empty(body('Lookup')?['value'])",actions=work,runAfter=done('Lookup'))
    select=dict(type='If',expression='@'+cond,actions={'Lookup':lookup,'IfNew':fresh},runAfter={})
    loop=dict(type='Foreach',foreach="@body('Browse')?['Rows']",actions={'Eligible':select},runAfter=done('Browse'),runtimeConfiguration={'concurrency':{'repetitions':1}})
    scope=dict(type='Scope',actions={'Browse':connector(sp,'Browse',{}),'EachRequest':loop},runAfter=done('Init'))
    failure=mail('support@example.invalid','SmartProcure '+name+' en échec','Vérifier la connexion, le journal et la version NAV. Exécution @{workflow().run.name}',{'Try':['Failed','TimedOut']})
    trigger=dict(type='Recurrence',recurrence=dict(frequency=freq,interval=interval),runtimeConfiguration={'concurrency':{'runs':1}})
    init=dict(type='InitializeVariable',inputs={'variables':[dict(name='Processed',type='integer',value=0)]},runAfter={})
    actions={'Init':init,'Try':scope,'Catch':failure,'Failed':dict(type='Terminate',inputs={'runStatus':'Failed'},runAfter={'Catch':['Succeeded','Failed','TimedOut']})}
    definition={'$schema':'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#','contentVersion':'1.0.0.0','triggers':{'Schedule':trigger},'actions':actions}
    Path(__file__).with_name(name+'.json').write_text(json.dumps(definition,indent=2,ensure_ascii=False),encoding='utf8')
