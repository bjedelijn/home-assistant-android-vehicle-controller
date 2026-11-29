import unittest
from ui import center

class BoundsTests(unittest.TestCase):
    def test_landscape(self):
        self.assertEqual(center("[978,728][1890,984]"), (1434,856))
    def test_invalid(self):
        for value in ("", "[0,0][0,0]", "[5,5][1,1]"):
            with self.assertRaises(ValueError):
                center(value)

if __name__ == "__main__":
    unittest.main()
