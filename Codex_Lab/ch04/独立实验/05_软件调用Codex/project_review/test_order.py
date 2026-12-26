import unittest
from order import validate
class TestOrder(unittest.TestCase):
    def test_valid(self): self.assertTrue(validate(1)); self.assertTrue(validate(99))
    def test_invalid(self): self.assertFalse(validate(0)); self.assertFalse(validate(100)); self.assertFalse(validate(True))
if __name__=="__main__":unittest.main()
