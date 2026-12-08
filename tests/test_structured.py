import unittest,unicodedata
import torch
from tinykk.linguistic import analyze,features,ABI,SIZES,SURFACES,FORWARD,RULES
from tinykk.structured import Ranker,StructuredEmbedding,RANKER_ABI,crf_loss
class TestStructured(unittest.TestCase):
    def test_oracle_examples(self):
        for w,c,r,t in [('người','wujk','ươi','huyền'),('tháng','thagj','ang','sắc'),('không','kogy','ông','ngang'),('được','dush','ươc','nặng'),('tuyết','tydb','uyêt','sắc'),('phải','faiz','ai','hỏi'),('giếng','jizb','iêng','sắc'),('gì','jil','i','huyền'),('quy','qy','uy','ngang')]:
            a=analyze(w);self.assertEqual((a.cvss,a.rime,a.tone),(c,r,t),w)
    def test_all_inventory(self):
        seen=set()
        for w in SURFACES[2:]:
            a=analyze(w);self.assertEqual(a.status,'known');self.assertNotIn(a.ids[3],seen);seen.add(a.ids[3])
            self.assertTrue(all(0<=i<n for i,n in zip(a.ids,SIZES)))
            self.assertEqual(features(unicodedata.normalize('NFD',w)),list(a.ids))
        self.assertEqual(len(seen),SIZES[3]-2)
        for w in FORWARD:self.assertEqual(analyze(w).status,'known',w)
    def test_collisions(self):
        for code,ws in RULES['CRITICAL_COLLISIONS'].items():
            a,b=map(analyze,ws);self.assertEqual(a.cvss,b.cvss);self.assertEqual(a.cvss,code);self.assertNotEqual(a.ids,b.ids);self.assertNotEqual(a.ids[3],b.ids[3])
        self.assertEqual(features('hòa')[:3],features('hoà')[:3]);self.assertNotEqual(features('hòa')[3],features('hoà')[3])
        self.assertNotEqual(features('lí')[3],features('lý')[3])
        self.assertEqual(analyze('yệnh').provenance,'legacy-alias')
    def test_unknown_and_bos(self):
        self.assertEqual(features(''),[1]*4)
        for w in ('AI','AI-27','OpenAI','https://example.org','🌱','xyz','\u0301'):
            self.assertEqual(features(w),[0]*4)
        self.assertEqual(features('Hòa'),features('hòa'));self.assertEqual(features('TIẾNG'),features('tiếng'))
        self.assertEqual(SIZES,(26,174,8,23363))
        self.assertNotEqual(features('a')[0],0);self.assertNotEqual(features('a')[0],1)
        with self.assertRaises(UnicodeEncodeError):features('\ud800')
    def test_embedding_gradient_and_transition(self):
        torch.manual_seed(27);m=StructuredEmbedding();words=['lí','lý','hoà','🌱','']
        parts=m.components(words);self.assertEqual(len(parts),4);self.assertEqual(m(words).shape,(5,32));self.assertEqual(m([]).shape,(0,32))
        self.assertFalse(torch.equal(m(['xyz']),m(['zyx'])))
        m(words).square().sum().backward()
        self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters()))
        rank=Ranker();es=[dict(p=p,w=w,t=0) for p in ['lí','lý'] for w in ['hòa','hoà']]
        v=rank(es);self.assertGreater(abs(float((v[0]-v[1]-v[2]+v[3]).detach())),1e-7)
        self.assertEqual(RANKER_ABI['schema'],'tinykk.structured/2')
    def test_tone_separation(self):
        self.assertEqual(len({features(w)[2] for w in ['ma','mà','mả','mã','má','mạ']}),6)
        self.assertEqual(len({features(w)[1] for w in ['ma','mà','mả','mã','má','mạ']}),1)
        self.assertNotEqual(features('ban')[1],features('băn')[1])
if __name__=='__main__':unittest.main()
