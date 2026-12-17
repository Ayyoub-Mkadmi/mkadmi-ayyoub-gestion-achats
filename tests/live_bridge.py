"""Opt-in check. Run from the repository root on the Windows demo host.
Use the signed-in identity for outbound NTLM inside this process only.
The gateway and inbound password exchange are deliberately outside this test.
"""
import json,sys,subprocess,uuid
from unittest.mock import patch
from pathlib import Path
from requests_ntlm import HttpNtlmAuth
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'bridge'))
import api

if __name__=='__main__':
    login=subprocess.check_output(['whoami'],text=True).strip().upper()
    people=json.loads((root/'.tools/actors.json').read_text(encoding='utf-8-sig'))
    if people[login][0]!='Employee':raise RuntimeError('Requires Employee in SP QA')
    api.app.config.update(TESTING=True,PEOPLE=people,NAV="http://localhost:7048/DynamicsNAV110/ODataV4/Company('SP%20QA')/SPRequests")
    client=api.app.test_client()
    marker='API QA '+uuid.uuid4().hex
    def check(condition,step):
        if not condition:raise RuntimeError(step)
        print('OK',step)
    def send(verb='GET',suffix='',**kw):
        return client.open('/requests'+suffix,method=verb,auth=(login,'local-test-only'),**kw)
    with patch.object(api,'HttpNtlmAuth',return_value=HttpNtlmAuth(None,None)):
        res=send()
        check(res.status_code==200,'Browse')
        check(all(r['OwnerId'].upper()==login for r in res.json['Rows']),'Owner scope')
        res=send('POST',json=dict(VendorNo='10000',ItemNo='1000',Qty=2,UnitCost=125,Purpose=marker))
        check(res.status_code==201,'CreateDraft')
        row=res.json
        key='/'+row['RequestId']
        headers={'If-Match':row['Version']}
        try:
            check(row['Amount']==250,'Amount')
            check(send('PATCH',key,headers=headers,json={'Qty':3}).status_code==200,'Change')
            check(send('PATCH',key,headers=headers,json={'Qty':4}).status_code==412,'Stale version rejected')
            row=next(r for r in send().json['Rows'] if r['Purpose']==marker)
            check(row['Amount']==375,'Reload')
        finally:
            matches=[r for r in send().json['Rows'] if r['Purpose']==marker and r['Stage']=='Draft']
            if len(matches)==1:
                check(send('DELETE',key,headers={'If-Match':matches[0]['Version']}).status_code==200,'RemoveDraft')
        check(not any(r['Purpose']==marker for r in send().json['Rows']),'Deletion confirmed')
