"""Daily public checks. Inspect native registration without invoking any tool."""
import json
import re
from pathlib import Path
from urllib.request import urlopen
import jsonschema
from drift import SITES, fetch

ROLES = {SITES[0]: ['portal'], SITES[1]: ['companion','repeater','room-server']}
BASE = Path(__file__).with_name('discovery.schema.json').read_bytes()


def contract(origin):
    if origin == SITES[0]:
        return BASE
    # Flasher adds a room-server context. All other schema bytes stay pinned.
    schema = json.loads(BASE)
    schema['properties']['contexts']['items']['properties']['role']['enum'] = ['portal', *ROLES[origin]]
    return (json.dumps(schema, indent=2, ensure_ascii=False)+'\n').encode()


def validate(origin, manifest, doc, registrations):
    jsonschema.validate(doc, json.loads(contract(origin)))
    assert doc['origin'] == origin and doc['peer'] == SITES[1-SITES.index(origin)]
    assert doc['data'] == origin+'data/v1/manifest.json'
    assert doc['siteRevision'] == manifest['siteRevision']
    assert doc['catalogRevision'] == manifest['revision']
    assert doc['guide'] == origin+'agents/'
    assert doc['capabilities'] == origin+'agents/capabilities.json'
    roles = ROLES[origin]
    assert [c['role'] for c in doc['contexts']] == roles
    for ctx in doc['contexts']:
        role = ctx['role']
        assert ctx['launch'] == (origin if role=='portal' else origin+'?role='+role)
        tools = ctx['tools']
        assert bool(tools) == doc['enabled']
        assert len(set(t['name'] for t in tools)) == len(tools)
        for t in tools:
            jsonschema.validate(t['example'], t['inputSchema'])
            assert t['effect'] == ('selection' if t['name'] in ('prepare_flash','prepare_configuration') else 'read')
        expected = [{k:t[k] for k in ('name','description','inputSchema')} for t in tools]
        assert sorted(expected,key=lambda t:t['name']) == sorted(registrations[role],key=lambda t:t['name']), role


def monitor(browser, origin, family):
    manifest = json.loads(fetch(origin+'data/v1/manifest.json'))
    # Compare the reviewed contract at each deployed commit, independently of main.
    revision = manifest['siteRevision']
    assert re.fullmatch('[0-9a-f]{40}',revision)
    repo = 'rdumesh.org' if origin == SITES[0] else 'flasher'
    source = f'https://raw.githubusercontent.com/RDUMesh/{repo}/{revision}/discovery.schema.json'
    with urlopen(source,timeout=15) as response:
        assert response.read() == contract(origin)
    raw = fetch(origin+'agents/capabilities.json')
    doc = json.loads(raw)
    if doc['experimentalAlias']:
        assert doc['experimentalAlias'] == origin+'.well-known/webmcp'
        assert fetch(origin+'.well-known/webmcp') == raw
    with urlopen(origin+'llms.txt',timeout=15) as response:
        assert response.headers.get_content_type() == 'text/plain'
        summary = response.read().decode()
    guide = browser.new_page(java_script_enabled=False)
    assert guide.goto(origin+'agents/').ok
    peer = SITES[1-SITES.index(origin)]
    assert guide.locator(f'a[href="{peer}"]').count() and peer in summary
    assert guide.locator(f'a[href="{peer}agents/"]').count() and peer+'agents/' in summary
    names = guide.locator('.tool h3').all_text_contents()
    assert names == [t['name'] for c in doc['contexts'] for t in c['tools']]
    assert names == re.findall(r'`([a-z0-9_]+)`',summary)
    guide.close()
    registrations = {}
    roles = ROLES[origin]
    for role in roles:
        page = browser.new_page(accept_downloads=False)
        page.add_init_script("""for (const api of ['serial','usb','hid','bluetooth'])
            Object.defineProperty(navigator,api,{value:undefined})""")
        page.route('**/firmware/**',lambda route: route.abort())
        launch = origin if role=='portal' else origin+'?role='+role
        assert page.goto(launch,wait_until='networkidle').ok
        page.wait_for_function("['ready','failed','partial','disabled','unsupported'].includes(document.documentElement.dataset.webmcpState)",timeout=18000)
        diagnostics = page.evaluate("""() => {
            const {webmcp,webmcpState,webmcpApi}=document.documentElement.dataset
            return [Number(webmcp),webmcpState,webmcpApi]
        }""")
        if family=='document':
            assert page.evaluate("typeof document.modelContext?.getTools==='function'"), 'Chrome document API unavailable'
            tools = page.evaluate("""async () => (await document.modelContext.getTools())
                .filter(t=>t.origin===location.origin && (t.source??t.window)===window)
                .map(t=>({name:t.name,description:t.description,inputSchema:t.inputSchema,
                    outputSchema:t.outputSchema,read:t.annotations?.readOnlyHint}))""")
            context = next(c for c in doc['contexts'] if c['role']==role)
            expected = {t['name']:t for t in context['tools']}
            for t in tools:
                descriptor = expected[t['name']]
                assert t.pop('outputSchema') == descriptor['outputSchema']
                assert t.pop('read') == (descriptor['effect']=='read')
        else:
            assert page.evaluate("typeof navigator.modelContextTesting?.listTools==='function'"), 'Legacy testing API unavailable'
            tools = page.evaluate('navigator.modelContextTesting.listTools()')
            for t in tools:
                t['inputSchema'] = json.loads(t['inputSchema'])
        want = [len(tools),'ready',family] if doc['enabled'] else [0,'disabled','none']
        assert diagnostics == want, (origin,role,diagnostics,want)
        registrations[role] = tools
        page.close()
    validate(origin,manifest,doc,registrations)
    print(origin,doc['siteRevision'],len(names),'advertised registrations verified')


if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    import os
    current = os.getenv('CHROME_CURRENT')
    executable = current or os.getenv('CHROME159')
    family = 'document' if executable else 'navigator'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable,args=['--enable-blink-features=WebMCP,WebMCPTesting'])
        print(family,browser.version,flush=True)
        if not current:
            assert browser.version.startswith('159.0.8154.113' if executable else '149.')
        for origin in SITES:
            monitor(browser,origin,family)
        browser.close()
