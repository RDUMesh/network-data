"""Validate public inputs and export a deterministic, commit-addressed bundle."""
import json
import hashlib
import subprocess
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).parent
COMPONENTS = ('network','channels','resources','service-area')


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('Duplicate property')
    return obj


def read():
    return {k: json.loads((ROOT/'data'/f'{k}.json').read_text(), object_pairs_hook=unique)
            for k in COMPONENTS}


def validate(data):
    schema = json.loads((ROOT/'schema.json').read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(data)
    counties = data['service-area']['seats']
    regions = [r['id'] for r in data['network']['regions']]
    profiles = data['network']['profiles']
    channels = {row['name']:row for row in data['channels']}
    if len(channels) != len(data['channels']) or len(regions) != len(set(regions)):
        raise ValueError('Duplicate channel or region')
    if any(c not in counties for row in channels.values() for c in row['counties']):
        raise ValueError('Unknown county')
    if not {profiles['companion']['scope'],profiles['phone']['channelScope'],
            profiles['phone']['manual']['defaultScope']} <= set(regions):
        raise ValueError('Unknown scope')
    if not set(profiles['repeater']['allowUnscopedText']) <= channels.keys():
        raise ValueError('Unknown repeater channel')
    for name in ('#emergency','#wardriving'):
        if not channels.get(name,{}).get('note'):
            raise ValueError('Required channel warning missing')
    if channels['#wardriving']['kind'] != 'automated' or channels['#emergency']['starter']:
        raise ValueError('Unsafe membership')


def encode(data):
    return (json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()


def bundle(data, revision):
    validate(data)
    digests = {k:hashlib.sha256(encode(v)).hexdigest() for k,v in data.items()}
    return encode(dict(schemaMajor=1,source='https://github.com/RDUMesh/network-data',
                       revision=revision,components=digests,data=data))


if __name__ == '__main__':
    rev = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    Path('catalog-v1.json').write_bytes(bundle(read(),rev))
