import unittest
from routes import points, distances, length, exact, nearest, two_opt, anneal

class RoutesTests(unittest.TestCase):
    def test_square(self):
        d=distances([(0,0),(1,0),(1,1),(0,1)])
        self.assertAlmostEqual(length(exact(d),d),4)
    def test_repeatable(self):
        self.assertEqual(points(8,42),points(8,42))
        d=distances(points(8,42))
        self.assertEqual(anneal(d,42),anneal(d,42))
    def test_all_valid(self):
        d=distances(points(7,42))
        for route in [exact(d),nearest(d),two_opt(d),anneal(d,42)]:
            self.assertEqual(sorted(route),list(range(7)))
            self.assertEqual(route[0],0)
    def test_quality(self):
        for seed in range(5):
            d=distances(points(7,seed))
            opt=length(exact(d),d)
            initial=length(nearest(d),d)
            for route in [two_opt(d),anneal(d,seed)]:
                val=length(route,d)
                self.assertGreaterEqual(val+1e-10,opt)
                self.assertLessEqual(val,initial+1e-10)
    def test_limit(self):
        with self.assertRaises(ValueError):exact(distances(points(10,42)))
