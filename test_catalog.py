import unittest
from jsonschema import ValidationError
from catalog import read, validate, bundle


class Contract(unittest.TestCase):
    def test_reproducible(self):
        self.assertEqual(bundle(read(),'1'*40),bundle(read(),'1'*40))

    def test_reject(self):
        for change in [
            lambda d:d['channels'].append(d['channels'][0]),
            lambda d:d['channels'][1].update(counties=['Nowhere']),
            lambda d:d['channels'][2].update(secret='private'),
            lambda d:d['network']['radio'].update(frequencyHz=910525),
            lambda d:d['network']['profiles']['companion'].update(scope='unknown'),
            lambda d:d['resources'].update(discord='javascript:invalid'),
            lambda d:d.update(schemaMajor=2),
        ]:
            data=read()
            change(data)
            with self.assertRaises((ValueError,ValidationError)):
                validate(data)
