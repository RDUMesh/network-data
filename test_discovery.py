import unittest
from copy import deepcopy
from discovery import SITES, validate


class DiscoveryTest(unittest.TestCase):
    def test_negative_fixtures(self):
        origin = SITES[1]
        manifest = dict(siteRevision='site',revision='pin')
        contexts = []
        registered = {}
        for role in ['companion','repeater','room-server']:
            schema = dict(type='object',required=['id'],additionalProperties=False,properties={
                'id':dict(type='string'), 'family':dict(type='string',enum=[role])})
            entry = dict(name='prepare_configuration' if role=='repeater' else 'prepare_flash',description='Select only',inputSchema=schema)
            registered[role] = [deepcopy(entry)]
            tool = dict(**entry,example={'id':'target'},effect='selection')
            contexts.append(dict(role=role,launch=origin+'?role='+role,tools=[tool]))
        doc = dict(format='RDUMesh discovery',version=1,site='flasher',origin=origin,peer=SITES[0],
                   guide=origin+'agents/',capabilities=origin+'agents/capabilities.json',
                   data=origin+'data/v1/manifest.json',siteRevision='site',catalogRevision='pin',
                   enabled=True,availability='Ready',safety='Manual',experimentalAlias=None,contexts=contexts)
        validate(origin,manifest,doc,registered)
        for key,value in [('siteRevision','stale'),('enabled',False),('peer',origin)]:
            with self.assertRaises(AssertionError):
                validate(origin,manifest,dict(doc,**{key:value}),registered)
        for mutation in ['name','required','enum','effect']:
            bad = deepcopy(doc)
            t = bad['contexts'][1]['tools'][0]
            if mutation=='name':
                t['name']='wrong'
            if mutation=='required':
                t['inputSchema']['required']=[]
            if mutation=='enum':
                t['inputSchema']['properties']['family']['enum']=['companion']
            if mutation=='effect':
                t['effect']='read'
            with self.assertRaises(AssertionError):
                validate(origin,manifest,bad,registered)
