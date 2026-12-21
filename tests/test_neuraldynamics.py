from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from neuraldynamics import crossings,hh_trace,lif_network,rates


class NeuralTests(unittest.TestCase):
    def test_removable_singularities(self):
        self.assertAlmostEqual(rates(-40)[0,0],1)
        self.assertAlmostEqual(rates(-55)[2,0],.1)

    def test_refinement_against_adaptive_solver(self):
        errors=[]
        for step in (.025,.0125):
            _,ref=hh_trace(10,step,"DOP853",duration=20)
            _,r=hh_trace(10,step,"RK4",duration=20)
            self.assertTrue(np.isfinite(r).all())
            errors.append(np.linalg.norm(ref[:,0]-r[:,0])/np.sqrt(len(r)))
        self.assertLess(errors[1],errors[0]/5)

    def test_lif_analytic_passive_trace(self):
        t=np.arange(0,3.1,.1)
        v,spikes=lif_network(t,[10],[[0]])
        np.testing.assert_allclose(v[:,0],-65+10*(1-np.exp(-t/18)),atol=1e-12)
        self.assertFalse(spikes.any())

    def test_interpolated_upward_crossing(self):
        np.testing.assert_allclose(crossings(np.arange(4),np.array([-2,2,2,-2])),[.5])
