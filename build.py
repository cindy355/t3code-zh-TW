import hashlib, json, os, re, shutil, struct
from pathlib import Path
from opencc import OpenCC

out = Path(__file__).parent
src = Path(os.environ['LOCALAPPDATA']) / 'Programs/t3code/resources/server.asar'
official_hash = '1a6f9c5a4e467f0870a15c3991d3ca587c900befd646f75a9f1bcfab308c0543'
def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()

if not src.exists() or digest(src) != official_hash:
    raise SystemExit('Expected the original T3 Code Beta 0.1.13 Windows server.asar.')
with src.open('rb') as f:
    _, header_size, _, json_size = struct.unpack('<IIII', f.read(16))
    tree = json.loads(f.read(json_size))
    start = 8 + header_size
    def content(entry):
        f.seek(start + int(entry['offset']))
        return f.read(entry['size'])
    client = tree['files']
    for part in ('apps','server','dist','client'):
        client = client[part]['files']
    assets = client['assets']['files']
    msgs = 'messages-Du1c-VEy.js'
    runtime = 'runtime-q2CqBlwp.js'
    simplified = 'zh-Bpl-CDQm.js'
    traditional = 'zh-TW-t3local1.js'
    texts = {k: content(v).decode() for k,v in assets.items() if k.endswith('.js')}
    def replace_once(s, old, new):
        assert s.count(old) == 1, old
        return s.replace(old, new)

    m = replace_once(texts[msgs], 'zh:`中文（简体）`', 'zh:`中文（简体）`,"zh-TW":`繁體中文（台灣）`')
    m = replace_once(m, '`sv`,`zh`]', '`sv`,`zh`,`zh-TW`]')
    texts[msgs] = replace_once(m, 'return i||na.test(n)?i:t.find', 'return i??(na.test(n)?t.find(e=>e==="zh-TW"):void 0)??t.find')
    loader = '"./translations/zh.json":()=>t(()=>import(`./'+simplified+'`),[])'
    texts[runtime] = replace_once(texts[runtime], loader, loader+','+loader.replace('zh.json','zh-TW.json').replace(simplified,traditional))
    cc = OpenCC('s2twp')
    vocabulary = {'會話':'對話','智慧體':'代理程式','側邊欄':'側欄','選項卡':'分頁','倉庫':'儲存庫','快捷鍵':'快速鍵','剪貼簿':'剪貼簿','字元串':'字串','拉取請求':'提取要求','金鑰串':'鑰匙圈','屏幕':'螢幕'}
    def convert(match):
        s = cc.convert(match[0])
        for a,b in vocabulary.items():
            s=s.replace(a,b)
        return s
    tw = re.sub(r'[㐀-鿿]+', convert, texts[simplified]).replace(simplified+'.map',traditional+'.map')
    # Assets have immutable URLs. Give each bundle that imports a changed bundle a new URL.
    ref = re.compile(r'[a-zA-Z0-9_$.-]+\.js\b')
    deps = {k:set(ref.findall(s)) & texts.keys() for k,s in texts.items()}
    changed = {msgs,runtime}
    while True:
        more = {k for k,v in deps.items() if v & changed}
        if more <= changed: break
        changed.update(more)
    renamed = {k:'tw1-'+k for k in changed}
    def rewrite(s):
        return ref.sub(lambda m:renamed.get(m[0],m[0]),s)
    entry = 'index-BJLHJTeB.js'
    assert entry in changed
    backup = out / 'server.original.asar'
    if backup.exists():
        if digest(backup) != official_hash: raise SystemExit('Existing backup does not match this build.')
    else: shutil.copyfile(src,backup)
    chunks=[]
    cursor=src.stat().st_size-start
    def append(folder,name,s):
        global cursor
        b=s.encode()
        block=4194304
        sha=lambda v:hashlib.sha256(v).hexdigest()
        folder[name]={'size':len(b),'offset':str(cursor),'integrity':{'algorithm':'SHA256','hash':sha(b),'blockSize':block,'blocks':[sha(b[i:i+block]) for i in range(0,len(b),block)]}}
        cursor+=len(b)
        chunks.append(b)
    append(assets,traditional,tw)
    for k in sorted(changed): append(assets,renamed[k],rewrite(texts[k]))
    append(client,'index.html',replace_once(content(client['index.html']).decode(),'/assets/'+entry,'/assets/'+renamed[entry]))
    h=json.dumps(tree,ensure_ascii=False,separators=(',',':')).encode()
    pad=(-len(h)) % 4
    dest=out/'server.zh-TW.asar'
    with dest.open('wb') as w:
        w.write(struct.pack('<IIII',4,len(h)+8+pad,len(h)+4+pad,len(h))+h+b'\0'*pad)
        f.seek(start)
        shutil.copyfileobj(f,w)
        for b in chunks:w.write(b)
    print('Updated frontend bundles:',len(changed),' Staged bytes:',dest.stat().st_size)
