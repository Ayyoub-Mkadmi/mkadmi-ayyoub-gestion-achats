"""Internal gateway. Credentials are passed only to the fixed NAV endpoint."""
import json, os, re, hashlib, hmac, time, subprocess
from urllib.parse import urlsplit
from datetime import datetime, timezone
import requests
from flask import Flask, request, abort, g
from requests_ntlm import HttpNtlmAuth
from werkzeug.exceptions import HTTPException

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 8192
EDIT = {'Purpose','VendorNo','ItemNo','Qty','UnitCost'}
PATHS = {('Employee','Draft'):{'Draft','PendingApproval'},
         ('Manager','PendingApproval'):{'Approved','Rejected'},
         ('Buyer','Approved'):{'Ordered'}, ('Buyer','Ordered'):{'Completed'}}

def configure_employee_demo():
    digest=os.environ.pop('SP_DEMO_DIGEST','')
    if not digest:
        return
    account=subprocess.check_output(['whoami'],text=True).strip().upper()
    expected="http://localhost:7048/DynamicsNAV110/ODataV4/Company('CRONUS%20UK%20Ltd.')/SPRequests"
    if (app.config['NAV']!=expected or not re.fullmatch('[a-f0-9]{64}',digest)
            or app.config['PEOPLE'].get(account,[None])[0]!='Employee'):
        raise SystemExit('Demo requires the current employee and local CRONUS.')
    app.config['DEMO']=(account,digest,time.monotonic()+7200)

@app.before_request
def identify():
    a=request.authorization
    if not a or a.type!='basic' or not a.username or not a.password:
        g.auth_issue = ('missing_basic' if not request.headers.get('Authorization')
                        else 'invalid_basic')
        abort(401)
    g.login=a.username.upper()
    g.people=app.config['PEOPLE']
    if g.login=='SP-DEMO':
        demo=app.config.get('DEMO')
        if (not demo or time.monotonic()>=demo[2] or
                not hmac.compare_digest(hashlib.sha256(a.password.encode()).hexdigest(),demo[1])):
            g.auth_issue='demo_denied'
            abort(401)
        g.login=demo[0]
        if g.people.get(g.login,[None])[0]!='Employee':
            abort(403)
        g.role='Employee'
        g.auth=HttpNtlmAuth(None,None)
        return
    if g.login not in g.people:
        abort(403)
    g.role=g.people[g.login][0]
    g.auth=HttpNtlmAuth(a.username,a.password)

@app.errorhandler(HTTPException)
def failed(e):
    headers={'WWW-Authenticate':'Basic realm="SmartProcure"'} if e.code==401 else {}
    body={'error':e.name}
    if e.code==401:
        body['stage']=g.get('auth_issue','nav_authentication')
    return body,e.code,headers

@app.after_request
def log_result(response):
    # No headers, request content, identities, credentials or identifiers.
    if app.config.get('LOG_RESULTS'):
        stage=g.get('auth_issue','nav_authentication' if response.status_code==401 else '-')
        print(datetime.now(timezone.utc).isoformat(),request.endpoint,
              response.status_code,stage,flush=True)
    return response

def nav(method='GET',suffix='',**kwargs):
    try:
        result=requests.request(method,app.config['NAV']+suffix,auth=g.auth,
                                timeout=(5,25),allow_redirects=False,**kwargs)
    except requests.RequestException:
        abort(502)
    if not 200<=result.status_code<300:
        abort(result.status_code if result.status_code in (400,401,403,404,409,412) else 502)
    return result.json() if result.content else {}

def key(k):
    if not re.fullmatch('DA[0-9]{6}',k):
        abort(400)
    return "('"+k+"')"

def visible(row):
    if g.role=='Employee': return row['OwnerId'].upper()==g.login
    if g.role=='Manager': return row['ManagerId'].upper()==g.login
    return g.role in ('Buyer','Reader')

def clean(row):
    if not visible(row): abort(403)
    out={k:v for k,v in row.items() if not k.startswith('@')}
    out['Version']=row['@odata.etag']
    for field in ('Owner','Manager'):
        out[field+'Email']=g.people.get(row[field+'Id'].upper(),['',''])[1]
    return out

@app.get('/')
def probe():
    # Some gateway clients probe the base URI before invoking an operation.
    nav(params={'$top':1,'$select':'RequestId'})
    return {'Connected':True}

@app.get('/requests')
def browse():
    data=nav(params={'$orderby':'RequestId desc','$top':501})
    if data.get('@odata.nextLink') or len(data['value'])>500: abort(413)
    return {'Login':g.login,'Role':g.role,'Rows':[clean(x) for x in data['value'] if visible(x)]}

@app.post('/requests')
def create():
    body=request.get_json()
    if g.role!='Employee' or not isinstance(body,dict) or set(body)-EDIT: abort(403)
    return clean(nav('POST',json=body,headers={'Prefer':'return=representation'})),201

@app.route('/requests/<rid>',methods=['PATCH','DELETE'])
def write(rid):
    path=key(rid)
    row=clean(nav(suffix=path))
    if request.headers.get('If-Match')!=row['Version']: abort(412)
    headers={'If-Match':row['Version']}
    role,old=g.role,row['Stage']
    if request.method=='DELETE':
        if (role,old)!=('Employee','Draft'): abort(403)
        nav('DELETE',path,headers=headers)
    else:
        body=request.get_json()
        if not isinstance(body,dict): abort(400)
        target=body.get('Stage',old)
        if target not in PATHS.get((role,old),set()): abort(403)
        allowed={'Stage'}
        if role=='Employee': allowed.update(EDIT)
        if role=='Manager': allowed.add('Reason')
        if set(body)-allowed: abort(403)
        if target=='Rejected' and not body.get('Reason','').strip(): abort(400)
        nav('PATCH',path,json=body,headers=headers)
    return {'Ok':True}

if __name__=='__main__':
    from waitress import serve
    endpoint=os.environ['SP_NAV']
    url=urlsplit(endpoint)
    if url.scheme!='https' and url.hostname not in ('localhost','127.0.0.1'):
        raise SystemExit('HTTPS required for remote NAV')
    with open(os.environ['SP_ACTORS'],encoding='utf-8-sig') as f:
        app.config.update(PEOPLE=json.load(f),NAV=endpoint,LOG_RESULTS=True)
    configure_employee_demo()
    serve(app,host='127.0.0.1',port=5081)
