import unittest
import numpy as np
from maxcut import cut, exact, local, landscape, qaoa_p1, sweep

class MaxCutTests(unittest.TestCase):
    def test_exact(self):
        value,bits=exact(); self.assertEqual(value,32); self.assertEqual(cut(bits),value)
    def test_local(self):
        value,bits,h=local((0,)*6); self.assertEqual(h,[0,21,29]); self.assertEqual(cut(bits),value)
        self.assertTrue(all(cut(bits[:i]+(1-bits[i],)+bits[i+1:])<=value for i in range(6)))
    def test_complement(self):
        states,costs=landscape(); np.testing.assert_array_equal(costs,costs[::-1])
    def test_normalization(self):
        _,costs=landscape(); self.assertAlmostEqual(qaoa_p1(.7,.4,costs).sum(),1)
    def test_zero_beta(self):
        _,costs=landscape(); np.testing.assert_allclose(qaoa_p1(.7,0,costs),np.full(64,1/64))
    def test_single_edge(self):
        _,costs=landscape(2,((0,1,1),)); p=qaoa_p1(np.pi/2,np.pi/8,costs,2)
        self.assertAlmostEqual(p@costs,1)
    def test_sweep(self):
        _,costs=landscape(); g,b,grid,gg,bb=sweep(costs,steps=7)
        self.assertAlmostEqual(qaoa_p1(gg,bb,costs)@costs,grid.max())

if __name__=='__main__': unittest.main()
