import itertools, tempfile, unittest, os
import numpy as np
import torch
from tinykk.model import TinyKk,PROFILES
from tinykk.structured import Ranker,crf_loss,partition,viterbi,features
from tinykk.distill import ByteTeacher,candidate_kd,path_rl
from tinykk.train import permutation
from tinykk.native import pack_rows,Native
class TestCore(unittest.TestCase):
    def test_profiles(self):
        torch.set_num_threads(2)
        for p in PROFILES:
            m=TinyKk(p,16);n=m.parameter_count
            if p=='edge50':self.assertTrue(49e6<n<51e6)
            with torch.no_grad():self.assertEqual(tuple(m(torch.tensor([[283,30,31]])).shape),(1,3,286))
            print(p,n,flush=True)
    def test_causal_and_qat(self):
        m=TinyKk('nano',16);m.quantize(True,True)
        x=torch.tensor([[283,30,31,32]]);y=x.clone();y[0,-1]=33
        torch.testing.assert_close(m(x)[:,:-1],m(y)[:,:-1])
        m(x).sum().backward();self.assertTrue(all(torch.isfinite(p.grad).all() for p in m.parameters() if p.grad is not None))
    def test_crf(self):
        edges=[dict(t=0,p='',w=w) for w in ['lí','lý']]+[dict(t=1,p=p,w=w) for p in ['lí','lý'] for w in ['hòa','hoà']]
        m=Ranker();z=m(edges);brute=torch.stack([z[i]+z[2+2*i+j] for i,j in itertools.product(range(2),repeat=2)])
        torch.testing.assert_close(partition(edges,z),brute.logsumexp(0));self.assertAlmostEqual(viterbi(edges,z)[0],float(brute.max()),places=6)
        t=ByteTeacher(['lý hòa','lý hòa','lí hoà'])
        loss=crf_loss(edges,z,['lý','hòa'])+candidate_kd(edges,z,t)+path_rl(edges,z,['lý','hòa'],t)
        loss.backward();self.assertTrue(torch.isfinite(loss));self.assertNotEqual(features('má')[2],features('mà')[2])
    def test_sampler(self):
        for n in (1,2,17,100,365222):
            a,b=permutation(n,3,27);self.assertEqual(len({(a*i+b)%n for i in range(n)}),n)
    @unittest.skipUnless(os.environ.get('TINYKK_NATIVE'),'build native library first')
    def test_native(self):
        native=Native(os.environ['TINYKK_NATIVE']);r=np.random.default_rng(27)
        for n in range(1,101):
            w=r.integers(-1,2,size=(7,n));x=r.integers(-127,128,size=n).astype(np.float32);x[0]=127
            np.testing.assert_allclose(native.matvec(pack_rows(w),x,n),w@x,rtol=0,atol=1e-4)
        bad=np.array([[255]],dtype=np.uint8)
        with self.assertRaises(ValueError):native.matvec(bad,np.ones(5),5)
if __name__=='__main__':unittest.main()
