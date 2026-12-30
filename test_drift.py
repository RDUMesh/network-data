import unittest
from drift import compare


class Drift(unittest.TestCase):
    def test_stagger(self):
        a=dict(network='n',starters='s',resources='r',**{'service-area':'geo'})
        def check(hours,**changes):
            compare({'components':a},{'components':dict(a,**changes)},hours*3600)
        check(1,resources='x')
        check(36,channels='portal-only')
        for age,change in [(24,dict(resources='x')),(0,dict(network='x')),(0,dict(starters='x'))]:
            with self.assertRaises(ValueError):
                check(age,**change)
