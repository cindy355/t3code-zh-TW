const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const b=fs.readFileSync(path.join(__dirname,'server.zh-TW.asar')), start=8+b.readUInt32LE(4),tree=JSON.parse(b.subarray(16,16+b.readUInt32LE(12)));
const client=tree.files.apps.files.server.files.dist.files.client.files, assets=client.assets.files;
function get(v){const off=start+Number(v.offset),s=b.subarray(off,off+v.size);assert.equal(crypto.createHash('sha256').update(s).digest('hex'),v.integrity.hash);return s.toString()}
async function mod(name){const m=new vm.SourceTextModule(get(assets[name]));await m.link(()=>{throw Error('Unexpected import')});await m.evaluate();return m.namespace}
(async()=>{
 const sg='zh-Bpl-CDQm.js',tw='zh-TW-t3local1.js',msg='tw1-messages-Du1c-VEy.js',rt='tw1-runtime-q2CqBlwp.js';
 const a=(await mod(sg)).default,b=(await mod(tw)).default,m=await mod(msg);
 assert.deepEqual(Object.keys(a).sort(),Object.keys(b).sort());
 function shape(v){if(typeof v==='string')return v.match(/\{|\}|\b(?:plural|selectordinal|select|one|other)\b|(?<=\{)[\w.]+/g);if(Array.isArray(v))return v.map(shape);if(v && typeof v==="object")return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,k==="c"?shape(x):x]));return v}
 for(const k of Object.keys(a)) assert.deepEqual(shape(a[k]),shape(b[k]),k);
 assert(m.a.includes('zh-TW')&&m.a.includes('zh'));
 for(const [selection,system,target] of [['zh-TW','en','zh-TW'],['system','zh-Hant-TW','zh-TW'],['system','zh-TW','zh-TW'],['system','zh-CN','zh'],['zh','zh-TW','zh'],['en','zh-TW','en']])assert.equal(m.o(selection,[system]).catalogLocale,target);
 assert.equal(m.c('zh-TW'),'繁體中文（台灣）');assert.equal(m.c('zh'),'中文（简体）');
 assert(get(assets[rt]).includes('"./translations/zh-TW.json":()=>t(()=>import(`./'+tw+'`),[])'));
 assert(get(client['index.html']).includes('/assets/tw1-index-'));
 for(const [name,v] of Object.entries(assets))if(name.startsWith('tw1-')){const module=new vm.SourceTextModule(get(v));for(const spec of module.dependencySpecifiers)if(spec.startsWith('./'))assert(assets[spec.slice(2)],name+' '+spec)}
 console.log('Verified catalog entries:',Object.keys(b).length,'; sample:',b['4bcfa3b976a421cf'],b['23be753133ae6950']);
})().catch(e=>{console.error(e);process.exitCode=1});
