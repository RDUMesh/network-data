"""Compare live releases. Ignore unrelated catalog revisions."""
import json
import hashlib
from urllib.request import urlopen
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

SITES = ['https://rdumesh.org/', 'https://flasher.rdumesh.org/']


def fetch(url):
    with urlopen(url, timeout=20) as r:
        if r.headers.get_content_type() != 'application/json' or r.url != url:
            raise ValueError('Unexpected resource '+url)
        return r.read()


def inspect(origin):
    manifest = json.loads(fetch(origin+'data/v1/manifest.json'))
    if manifest['schemaMajor'] != 1:
        raise ValueError('Unsupported schema')
    for name, entry in manifest['files'].items():
        url = origin+'data/v1/'+name+'.json'
        if entry['url'] != url or hashlib.sha256(fetch(url)).hexdigest()!=entry['sha256']:
            raise ValueError('Mismatched asset '+url)
    print(origin,manifest['siteRevision'],manifest['revision'],list(manifest['files']))
    return manifest


def compare(a,b,age):
    keys = {'network','starters','service-area','resources'}
    changed = sorted(k for k in keys if a['components'][k] != b['components'][k])
    if changed:
        if set(changed) & {'network','starters'} or age>=86400:
            raise ValueError('Divergent public data '+str(changed))
        print('::warning::Compatible rollout in progress '+str(changed))


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as pool:
        portal,flasher=pool.map(inspect,SITES)
    age=0
    if portal['revision'] != flasher['revision']:
        # Time since the later consumer adopted its pin, not the age of a routine image rebuild.
        dates=[]
        for repo,data in zip(['rdumesh.org','flasher'],[portal,flasher]):
            url=f"https://api.github.com/repos/RDUMesh/{repo}/commits?path=catalog/lock.json&sha={data['siteRevision']}&per_page=1"
            with urlopen(url,timeout=20) as r:
                dates.append(json.load(r)[0]['commit']['committer']['date'])
        age=(datetime.now(timezone.utc)-datetime.fromisoformat(max(dates).replace('Z','+00:00'))).total_seconds()
    compare(portal,flasher,age)
