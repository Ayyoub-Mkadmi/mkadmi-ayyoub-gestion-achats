"""Render equivalent NAV 2018 object sources. No connection to NAV."""
import re
from pathlib import Path
root=Path(__file__).parent
rules=(root/'rules.txt').read_text(encoding='utf-8-sig')
tables=[
('SP Request','RequestId:Code20 OwnerId:Code50 ManagerId:Code50 VendorNo:Code20 ItemNo:Code20 Qty:Decimal UnitCost:Decimal Amount:Decimal Purpose:Text100 Stage:Option Reason:Text100 CreatedOn:Date DueOn:Date OrderNo:Code20','Draft,PendingApproval,Approved,Rejected,Ordered,Completed'),
('SP Actor','Login:Code50 Profile:Option ManagerId:Code50 Enabled:Boolean','Employee,Manager,Buyer')]
al=[]
cal=[]
def obj(kind,num,name,body):
    cal.append(f'OBJECT {kind} {num} {name}\n{{\n  OBJECT-PROPERTIES\n  {{\n    Version List=SP1.0;\n  }}\n'+body+'\n}')
def code(text=''):
    return '  CODE\n  {\n'+text+'\n    BEGIN\n    END.\n  }'
triggers=dict(Insert='Initialise(Rec)',Modify='Change(Rec,xRec)',Delete='CheckOwner(Rec)')
for j,(name,spec,options) in enumerate(tables):
    n=50100+j
    fs=[s.split(':') for s in spec.split()]
    fields=[];controls=[];af=[];ac=[]
    for i,(key,t) in enumerate(fs,1):
        rel={'VendorNo':'Vendor','ItemNo':'Item'}.get(key)
        extra='OptionString='+options+';' if t=='Option' else ('TableRelation='+rel+';' if rel else '')
        fields.append('    { '+str(i).ljust(5)+';   ;'+key.ljust(20)+';'+t.ljust(14)+';'+extra.rstrip(';')+' }')
        edit='Editable=No;' if not j and key in 'RequestId OwnerId ManagerId Amount CreatedOn DueOn OrderNo'.split() else ''
        controls.append(f'    {{ {i+10} ;2 ;Field ;  ;{edit}SourceExpr={key} }}')
        typ=re.sub(r'(\d+)',r'[\1]',t)
        af.append(f'        field({i}; {key}; {typ}) {{ '+extra.replace('OptionString','OptionMembers')+' }')
        ac.append(f'                field({key}; {key}) {{ ApplicationArea = All; '+edit.replace('No;','false;')+' }')
    at='';ct='';var=''
    if not j:
        for event,call in triggers.items():
            at+=f'    trigger On{event}()\n    begin\n        Rules.{call};\n    end;\n'
            ct+=f'    On{event}=BEGIN\n               Rules.{call};\n             END;\n'
        at+="    trigger OnRename()\n    begin\n        Error('Immutable key.');\n    end;\n"
        ct+="    OnRename=BEGIN\n               ERROR('Immutable key.');\n             END;\n"
        at+='    var Rules: Codeunit "SP Rules";'
        var='    VAR\n      Rules@1000 : Codeunit 50100;\n'
    pk=fs[0][0]
    al.append(f'table {n} "{name}"\n{{\n    fields\n    {{\n'+'\n'.join(af)+'\n    }\n    keys { key(PK; '+pk+') { Clustered=true; } }\n'+at+'\n}')
    obj('Table',n,name,'  PROPERTIES\n  {\n'+ct+'  }\n  FIELDS\n  {\n'+'\n'.join(fields)+'\n  }\n  KEYS\n  {\n    {    ;'+pk+';Clustered=Yes }\n  }\n  FIELDGROUPS\n  {\n  }\n'+code(var))
    al.append(f'page {n} "{name}s"\n{{\n    PageType=List;\n    SourceTable="{name}";\n    DelayedInsert=true;\n    layout\n    {{\n        area(content)\n        {{\n            repeater(Rows)\n            {{\n'+'\n'.join(ac)+'\n            }\n        }\n    }\n}')
    obj('Page',n,name+'s',f'  PROPERTIES\n  {{\n    PageType=List;\n    SourceTable=Table{n};\n    DelayedInsert=Yes;\n  }}\n  CONTROLS\n  {{\n    {{ 1 ;0 ;Container ; ;ContainerType=ContentArea }}\n    {{ 2 ;1 ;Group ; ;GroupType=Repeater }}\n'+'\n'.join(controls)+'\n  }\n'+code())
al.append('codeunit 50100 "SP Rules"\n{\n'+'\n'.join('    '+line for line in rules.splitlines())+'\n}')
ids={'"SP Request"':50100,'"SP Actor"':50101,'Vendor':23,'Item':27,'"Purchase Header"':38,'"Purchase Line"':39,'"Purch. Rcpt. Line"':121,'NoSeriesManagement':396}
cr=rules
for key,val in ids.items(): cr=cr.replace(' : Record '+key,' : Record '+str(val)).replace(' : Codeunit '+key,' : Codeunit '+str(val))
counter=iter(range(1000,2000))
cr=re.sub(r'(\w+)(?= : (?:Record|Codeunit))',lambda m:m[0]+'@'+str(next(counter)),cr)
cr=re.sub(r'PROCEDURE (\w+)(\(.*\))',lambda m:'PROCEDURE '+m[1]+'@'+str(next(counter))+m[2]+';',cr)
obj('Codeunit',50100,'SP Rules','  PROPERTIES\n  {\n  }\n'+code('\n'.join('    '+line for line in cr.splitlines())))
al.append("""report 50100 "SP Approval Backlog"
{
    ProcessingOnly=true;
    dataset
    {
        dataitem(Request; "SP Request")
        {
            DataItemTableView=where(Stage=const(PendingApproval));
            RequestFilterFields=ManagerId,DueOn;
            trigger OnAfterGetRecord()
            begin
                CountPending += 1;
                Exposure += Amount;
                if DueOn < Today then Late += 1;
            end;
        }
    }
    trigger OnPostReport()
    begin
        Message('Pending: %1 | Overdue: %2 | Total LCY: %3',CountPending,Late,Exposure);
    end;
    var
        CountPending: Integer;
        Late: Integer;
        Exposure: Decimal;
}""")
obj('Report',50100,'SP Approval Backlog',"""  PROPERTIES
  {
    ProcessingOnly=Yes;
    OnPostReport=BEGIN
                   MESSAGE('Pending: %1 | Overdue: %2 | Total LCY: %3',CountPending,Late,Exposure);
                 END;
  }
  DATASET
  {
    { 1 ; ;DataItem;Request;
      DataItemTable=Table50100;
      DataItemTableView=WHERE(Stage=CONST(PendingApproval));
      ReqFilterFields=ManagerId,DueOn;
      OnAfterGetRecord=BEGIN
                         CountPending += 1;
                         Exposure += Amount;
                         IF DueOn < TODAY THEN Late += 1;
                       END; }
  }
  REQUESTPAGE
  {
    PROPERTIES
    {
    }
    CONTROLS
    {
    }
  }
  LABELS
  {
  }
"""+code("""    VAR
      CountPending@1000 : Integer;
      Late@1001 : Integer;
      Exposure@1002 : Decimal;
""")+'\n  RDLDATA\n  {\n  }')
(root/'al/SmartProcure.al').write_text('\n\n'.join(al),encoding='utf-8')
(root/'SmartProcure.txt').write_text('\n\n'.join(cal)+'\n',encoding='cp850')
