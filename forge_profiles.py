"""Build Forge Hub profiles from official Windows Legacy artifacts, never an installed server."""
from pathlib import Path
import hashlib, json, re, shutil, tempfile, urllib.request, sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build-forge'
CATALOG = ROOT / 'profiles.json'
DLL = 'citizen-server-state-fivesv.dll'
SITES = [bytes.fromhex(x) for x in (
    'bf32000000eb164c8bbda8000000bf32', 'bf32000000807d00000f843601000048',
    '48c1ef02e99c0000004084f60f849300', 'b80c000000480f42f8498b1424440fb7')]
def sha(data):
    return hashlib.sha256(data).hexdigest()

def render(data, delay):
    if delay not in (10,25) or not data.startswith(b'MZ') or any(data.count(s)!=1 for s in SITES):
        raise ValueError('Unrecognized instruction contexts. Manual review required.')
    offsets = [data.index(s) for s in SITES]
    if [x-offsets[0] for x in offsets] != [0,14,330,486]:
        raise ValueError('Layout changed. Manual review required.')
    result = bytearray(data)
    for index, value in [(0,delay),(1,delay),(3,delay//4)]:
        result[offsets[index]+1] = value
    if sum(a!=b for a,b in zip(data,result))!=3:
        raise ValueError('Unexpected changed bytes')
    return result

def generate(sources):
    OUT.mkdir(exist_ok=True)
    groups = json.loads(CATALOG.read_text('utf8'))['artifacts'] if CATALOG.exists() else []
    for build,data in sources:
        if not re.fullmatch('[0-9]{3,8}',build):
            raise ValueError(build)
        original = sha(data)
        known = next((m for m in groups if build in m['builds']), None)
        if known and known['originalSha256']!=original:
            raise ValueError('Published build changed: '+build)
        group = next((m for m in groups if m['originalSha256']==original),None)
        if not group:
            group = dict(artifactBuild=build, builds=[], dllPath=DLL, originalSha256=original,
                         notice='Perfis experimentais. Teste o tráfego e a carga do servidor.',profiles=[])
            groups.append(group)
        profiles=[]
        for name,delay in [('balanced',25),('responsive',10)]:
            result=render(data,delay)
            dest=OUT/group['artifactBuild']/name/DLL
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_bytes(result)
            if sha(dest.read_bytes())!=sha(result):
                raise ValueError('Write verification failed')
            profiles.append(dict(id=name,syncDelayMs=delay,sha256=sha(result)))
        if group['profiles'] and group['profiles']!=profiles:
            raise ValueError('Profile mismatch')
        group['profiles']=profiles
        group['builds']=sorted(set(group['builds']+[build]),key=int)
        print(build,original,group['artifactBuild'])
    candidate=OUT/'profiles.json'
    candidate.write_text(json.dumps(dict(schemaVersion=2,artifacts=groups),ensure_ascii=False,indent=2)+'\n','utf8')
    print('Review before publishing:',candidate)

def fetch(builds):
    import py7zr
    with urllib.request.urlopen('https://docs.fivem.net/docs/server-download/?platform=legacy&os=windows',timeout=40) as r:
        page=r.read().decode()
    raw=re.search(r'<script[^>]*__NEXT_DATA__[^>]*>(.*?)</script>',page,re.S)
    catalog=json.loads(raw[1])['props']['pageProps']['legacy']
    latest=catalog['latest']['windows']
    recommended=catalog['recommended']['windows']
    entries=latest+(recommended if isinstance(recommended,list) else [recommended])
    for build in builds or [latest[0]['subtitle'].split()[-1]]:
        item=next((e for e in entries if e['subtitle']=='build '+build),None)
        if not item: raise ValueError('Build absent from Cfx catalog: '+build)
        url=item['downloadURL']
        if not re.fullmatch(r'https://(cfx-downloads\.akamaized\.net/prod/[a-f0-9-]+|runtime\.fivem\.net/artifacts/fivem/build_server_windows/master/\d+-[a-f0-9]+)/server\.7z',url):
            raise ValueError('Unknown Cfx URL')
        with tempfile.TemporaryDirectory() as folder:
            archive=Path(folder)/'server.7z'
            with urllib.request.urlopen(url,timeout=180) as r, archive.open('xb') as f:
                shutil.copyfileobj(r,f)
            with py7zr.SevenZipFile(archive,'r') as z:
                if z.getnames().count(DLL)!=1: raise ValueError('Missing or ambiguous DLL')
                z.extract(path=folder,targets=[DLL])
            yield build,(Path(folder)/DLL).read_bytes()

if __name__=='__main__':
    generate(fetch(sys.argv[1:]))
