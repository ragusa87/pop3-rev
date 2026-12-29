import unittest
from geo import quarters
class Quarters(unittest.TestCase):
    def test_flat(self): self.assertEqual(quarters(5,5,5,5,384),4)
    def test_cliff(self): self.assertEqual(quarters(0,900,0,900,384),0)
    def test_one_high_corner_leaves_the_far_triangle(self): self.assertEqual(quarters(900,0,0,0,384),1)
    def test_limit_is_included(self): self.assertEqual(quarters(0,384,0,384,384),4)
if __name__=="__main__": unittest.main()
