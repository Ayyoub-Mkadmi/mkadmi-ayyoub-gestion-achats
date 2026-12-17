import sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bridge'))
import api

class BridgeTests(unittest.TestCase):
    def setUp(self):
        api.app.config.update(TESTING=True,PEOPLE={r:[r,''] for r in ['EMPLOYEE','MANAGER','BUYER','READER']})
        api.app.config['PEOPLE']={k:[k.title(),''] for k in api.app.config['PEOPLE']}
        self.c=api.app.test_client()
        self.r=dict(RequestId='DA000001',OwnerId='EMPLOYEE',ManagerId='MANAGER',Stage='Draft')
        self.r['@odata.etag']='v1'
        p=patch('api.nav',return_value=self.r)
        self.nav=p.start()
        self.addCleanup(p.stop)
    def call(self,role='Employee',verb='PATCH',ver='v1',**body):
        return self.c.open('/requests/DA000001',method=verb,auth=(role,'fiction'),headers={'If-Match':ver},json=body).status_code
    def test_matrix(self):
        valid={('Employee','Draft','Draft'),('Employee','Draft','PendingApproval'),
               ('Manager','PendingApproval','Approved'),('Manager','PendingApproval','Rejected'),
               ('Buyer','Approved','Ordered'),('Buyer','Ordered','Completed')}
        stages='Draft PendingApproval Approved Rejected Ordered Completed'.split()
        for role in ['Employee','Manager','Buyer','Reader']:
            for old in stages:
                self.r['Stage']=old
                for new in stages:
                    body={'Stage':new}
                    if role=='Manager': body['Reason']='test'
                    self.assertEqual(self.call(role,**body),200 if (role,old,new) in valid else 403)
    def test_stale(self):
        self.assertEqual(self.call(ver='old'),412)
    def test_injection(self):
        self.assertEqual(self.call(Amount=1),403)
    def test_ownership(self):
        self.r['OwnerId']='OTHER'
        self.assertEqual(self.call(),403)
    def test_list(self):
        self.nav.return_value={'value':[self.r,dict(self.r,OwnerId='OTHER')]}
        self.assertEqual(len(self.c.get('/requests',auth=('Employee','fiction')).json['Rows']),1)
    def test_reason(self):
        self.r['Stage']='PendingApproval'
        self.assertEqual(self.call('Manager',Stage='Rejected'),400)
    def test_delete(self):
        self.assertEqual(self.call(verb='DELETE'),200)
        self.r['Stage']='Approved'
        self.assertEqual(self.call(verb='DELETE'),403)
    def test_create(self):
        self.assertEqual(self.c.post('/requests',json={'Qty':1},auth=('Employee','fiction')).status_code,201)
    def test_gateway_probe(self):
        denied=self.c.get('/')
        self.assertEqual(denied.status_code,401)
        self.assertIn('Basic',denied.headers['WWW-Authenticate'])
        self.nav.assert_not_called()
        self.assertEqual(self.c.get('/',auth=('Employee','fiction')).json,{'Connected':True})
        self.nav.assert_called_once_with(params={'$top':1,'$select':'RequestId'})
    def test_auth_stages(self):
        self.assertEqual(self.c.get('/requests').json['stage'],'missing_basic')
        invalid=self.c.get('/requests',auth=('Employee',''))
        self.assertEqual(invalid.json['stage'],'invalid_basic')
        self.nav.assert_not_called()
        self.nav.side_effect=lambda **kw:api.abort(401)
        rejected=self.c.get('/requests',auth=('Employee','fiction'))
        self.assertEqual(rejected.status_code,401)
        self.assertEqual(rejected.json['stage'],'nav_authentication')
        self.assertNotIn('fiction',rejected.get_data(as_text=True))
    def test_demo_is_scoped(self):
        demo=('EMPLOYEE',api.hashlib.sha256(b'fiction').hexdigest(),api.time.monotonic()+60)
        with patch.dict(api.app.config,DEMO=demo):
            self.assertEqual(self.c.get('/requests',auth=('SP-DEMO','wrong')).status_code,401)
            self.nav.assert_not_called()
            self.assertEqual(self.call('SP-DEMO',Stage='Approved'),403)
            self.r['OwnerId']='OTHER'
            self.assertEqual(self.call('SP-DEMO',verb='DELETE'),403)
            api.app.config['DEMO']=('MANAGER',demo[1],demo[2])
            self.assertEqual(self.call('SP-DEMO'),403)
            api.app.config['DEMO']=('EMPLOYEE',demo[1],0)
            self.assertEqual(self.call('SP-DEMO'),401)
    def test_anonymous(self):
        self.assertEqual(self.c.get('/requests').status_code,401)
if __name__=='__main__': unittest.main()
