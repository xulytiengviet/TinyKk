import json,subprocess,sys,unittest
from tinykk import linguistic as L
from tinykk.core_contract import core_manifest,verify_core,check_checkpoint_contract
class FrozenCoreTests(unittest.TestCase):
    def test_full_mapping(self):
        self.assertEqual(verify_core(),core_manifest())
    def test_read_only_rules(self):
        for table,key in [(L.INITIAL,'ph'),(L.FORWARD,'a'),(L.OI,'f'),(L.RI,'a'),(L.SI,'a'),(L.TONES,'\u0301'),(L.RULES,'BASE_ROWS')]:
            with self.assertRaises(TypeError):table[key]=None
        with self.assertRaises(TypeError):L.RULES['BASE_ROWS'][0][0]='x'
    def test_snapshot_mutation(self):
        a=L.feature_abi();a['sizes'][0]=0
        self.assertEqual(L.feature_abi()['sizes'][0],26)
        m=core_manifest();m['fields'][0]='other';self.assertEqual(core_manifest()['fields'][0],'onset')
        from tinykk.structured import ranker_abi,RANKER_ABI
        old=RANKER_ABI['embedding_dim']
        try:
            RANKER_ABI['embedding_dim']=999
            self.assertEqual(ranker_abi()['embedding_dim'],32)
        finally:RANKER_ABI['embedding_dim']=old
    def test_checkpoint_guard(self):
        check_checkpoint_contract({'core_contract':core_manifest()});check_checkpoint_contract({})
        m=core_manifest();m['mapping_sha256']='0'*64
        with self.assertRaises(ValueError):check_checkpoint_contract({'core_contract':m})
    def test_torch_free(self):
        src="import sys,json; from tinykk.core_contract import verify_core; print(json.dumps(verify_core())); assert 'torch' not in sys.modules"
        p=subprocess.run([sys.executable,'-c',src],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout),core_manifest())
if __name__=='__main__':unittest.main()
