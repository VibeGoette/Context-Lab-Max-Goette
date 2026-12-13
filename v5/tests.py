"""Small exhaustive tests with no corpus or model downloads."""
import itertools
from random import Random
import unittest

from audit import two_pairs, fraction
from oracle import best_four


class PlanningTests(unittest.TestCase):
    def test_exact_oracle_versus_enumeration(self):
        rng = Random(41013)
        for n in range(4, 13):
            for _ in range(40):
                original = rng.sample(range(n),4)
                spans = [tuple(sorted(rng.choices(range(n),k=2))) for _ in range(10)]
                units = [range(i,j+1) for i,j in spans]
                def key(sel):
                    return (sum(set(u)<=set(sel) for u in units),
                            len(set(original)&set(sel)), tuple(-i for i in sel))
                expected = max(itertools.combinations(range(n),4),key=key)
                got,count = best_four(n,spans,original)
                self.assertEqual(list(expected),got)
                self.assertEqual(count,key(expected)[0])
                self.assertEqual(count/len(spans),fraction(units,got))

    def test_pairs_versus_enumeration(self):
        rng=Random(41013)
        for n in range(4,32):
            for _ in range(20):
                s=[rng.randrange(10) for i in range(n-1)]
                _,a,b=max((s[a]+s[b],-a,-b) for a,b in itertools.combinations(range(n-1),2) if b-a>1)
                self.assertEqual(two_pairs(s),[-a,1-a,-b,1-b])

    def test_boundary_and_full_length(self):
        self.assertEqual(best_four(7,[(0,4),(1,4),(0,0),(2,2),(4,4)],[1,2,3,4]),([1,2,3,4],3))
        self.assertEqual(best_four(7,[(0,6)],[0,2,4,6]),([0,2,4,6],0))


if __name__=='__main__':
    unittest.main()
