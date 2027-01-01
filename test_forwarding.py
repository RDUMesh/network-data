import unittest
from catalog import read, validate

class Forwarding(unittest.TestCase):
    def test_policy(self):
        data = read()
        validate(data)
        profiles = data['network']['profiles']
        self.assertEqual([profiles[k]['pathBytes'] for k in ('repeater','companion')],[3,2])
        policy = profiles['repeater']['forwarding']
        commands = policy['commands']
        self.assertEqual(commands[8:], ['region allowf *','region save'])
        self.assertEqual(len(policy['readback']),8)
        for slot,line in enumerate(commands[:8],1):
            self.assertTrue(line.startswith(f'set flood.rule.{slot} '))
        self.assertFalse(any(word in ' '.join(commands) for word in ('stop','public','#hamradio','#rdumesh','hashbytes','appid','del ')))

    def test_radio_floods(self):
        # Model only the pinned predicates, independent gates supplied by caller.
        rows = read()['network']['profiles']['repeater']['forwarding']['commands'][:8]
        def allowed(kind,hops=0,scoped=False,channel='',mode='radio',maintenance=False,used=0,gates=True):
            for row in rows:
                fields = dict(token.split('=',1) for token in row.split() if '=' in token)
                if fields['type'] not in (kind,'any') or mode not in fields.get('mode','radio').split(','):
                    continue
                if fields.get('channel',channel)!=channel or ('in' in fields and scoped):
                    continue
                if hops < int(fields.get('hops','all').replace('all','0').rstrip('+')):
                    continue
                if maintenance and fields.get('suspend')=='tempradio':
                    continue
                if ' drop' in row or ('rate' in fields and used>=int(fields['rate'].split('/')[0])):
                    return False
            return gates
        for kind in ('grp_txt','txt_msg','advert','control','path','anon_req'):
            self.assertTrue(allowed(kind,10))
            self.assertFalse(allowed(kind,gates=False))
        for channel in ('meshmapper/0x01D0','other'):
            for kind in ('req','group_data'):
                self.assertTrue(allowed(kind,9,channel=channel))
                self.assertFalse(allowed(kind,10,channel=channel))
                self.assertTrue(allowed(kind,10,True,channel))
        for kind in ('req','path','anon_req'):
            self.assertTrue(allowed(kind,used=5))
            self.assertFalse(allowed(kind,scoped=True,used=6))
        for mode,hops,result in [('radio',2,True),('radio',3,False),('bridge',0,False),('cross',0,False)]:
            self.assertEqual(allowed('grp_txt',hops,channel='#wardriving',mode=mode),result)
        self.assertFalse(allowed('ota'))
        self.assertTrue(allowed('ota',maintenance=True))
