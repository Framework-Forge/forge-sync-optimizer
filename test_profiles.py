import unittest
from forge_profiles import SITES, render

class ProfileTests(unittest.TestCase):
    def setUp(self):
        data = bytearray(640)
        data[:2] = b'MZ'
        for pos, context in zip((50,64,380,536), SITES):
            data[pos:pos+len(context)] = context
        self.data = bytes(data)

    def test_profiles(self):
        for delay in (10,25):
            changed = render(self.data,delay)
            diff = [(i,y) for i,(x,y) in enumerate(zip(self.data,changed)) if x!=y]
            self.assertEqual(diff,[(51,delay),(65,delay),(537,delay//4)])

    def test_missing_ambiguous_or_shifted(self):
        for data in (self.data[:500], self.data+SITES[2], self.data[:100]+b'x'+self.data[100:]):
            with self.assertRaises(ValueError):
                render(data,25)

    def test_unsupported_delay(self):
        with self.assertRaises(ValueError):
            render(self.data,1)
