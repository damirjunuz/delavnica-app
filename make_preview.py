"""Build a self-contained, explicitly labelled demo; never used by the server."""
from pathlib import Path
import json
import datetime as dt

ROOT = Path(__file__).parent
stamp = dt.datetime.now(dt.timezone.utc).isoformat()
today = dt.date.today()


def sample(i, code, title, offset, **statuses):
    return dict(id=f'{i:024x}', version=1, created=stamp, updated=stamp,
                code=code, title=title, owner='Damir' if i % 2 else 'Sodelavec',
                due=(today + dt.timedelta(days=offset)).isoformat(),
                archived=False,
                **{**dict(extras=[], with_doors=False, door_cutting='na', door_punching='na', door_assembly='na', door_packing='na', doors_dispatch='na', with_windows=False, window_cutting='na', window_punching='na', window_assembly='na', window_packing='na', windows_dispatch='na', job_type='facade', punching='na', anchors_dispatch='waiting', small_material_dispatch='waiting', caps_dispatch='waiting', subcaps_dispatch='waiting', caps='Kape – 20 kos', subcaps='Podkape – 20 kos', caps_status='manufacturing', subcaps_status='manufacturing', sheet_papers_date='', raw_sheet_papers_date='', anchors='Sidra SDe 12 – 12 kos', anchors_status='done', small_material_status='done', small_material='Vijaki M8 – 24 kos\nSidra – 12 kos', notes='Izmišljen primer za predogled.', documentation='done', material='done', cutting='waiting',
                          machining='waiting', assembly='waiting', packing='waiting',
                          sheet_dispatch='waiting' if statuses.get('sheet','na')!='na' else 'na', raw_sheet='na', raw_sheet_dispatch='waiting' if statuses.get('raw_sheet','na')!='na' else 'na', sheet='na', dispatch='waiting'), **statuses})


seeds = [
    sample(1, 'SDe 11', 'Fasada · severni del', 2, cutting='done', machining='active', sheet='awaiting_paint', dispatch='done', with_windows=True, window_cutting='done', window_punching='active', window_assembly='waiting', window_packing='waiting', windows_dispatch='waiting', with_doors=True, door_cutting='done', door_punching='na', door_assembly='active', door_packing='waiting', doors_dispatch='waiting', raw_sheet='done', raw_sheet_dispatch='done', extras=[dict(id='abcdef123456', name='Naknadna obroba pri vhodu', status='active', dispatch='waiting')]),
    sample(2, 'SDe 12', 'Aluminijasta vrata · pritličje', 4, material='blocked', raw_sheet='ordered', notes='Primer zastoja: manjkajo profili za vrata.'),
    sample(3, 'OK 15', 'Okna · 1. nadstropje', 1, job_type='windows', documentation='na', material='na', cutting='done', machining='na', punching='active', assembly='waiting', packing='waiting', anchors_status='na', anchors_dispatch='na', small_material_status='na', small_material_dispatch='na', caps_status='na', caps_dispatch='na', subcaps_status='na', subcaps_dispatch='na'),
    sample(4, 'SDe 16', 'Vhodna stena · objekt B', 6, material='ordered', documentation='active', sheet='manufacturing', sheet_papers_date=today.isoformat()),
    sample(5, 'SDe 17', 'Steklena stena · delavnica', 3, cutting='done', machining='done', assembly='active'),
    sample(6, 'VR 21', 'Vhodna vrata · objekt C', 4, job_type='doors', documentation='na', material='na', cutting='done', machining='active', assembly='waiting', packing='waiting', anchors_status='na', anchors_dispatch='na', small_material_status='na', small_material_dispatch='na', caps_status='na', caps_dispatch='na', subcaps_status='na', subcaps_dispatch='na'),
    sample(7, 'DS 22', 'Drsna stena · terasa', 5, job_type='sliding_wall', documentation='na', material='na', cutting='active', machining='waiting', assembly='waiting', packing='waiting', anchors_status='na', anchors_dispatch='na', small_material_status='na', small_material_dispatch='na', caps_status='na', caps_dispatch='na', subcaps_status='na', subcaps_dispatch='na'),
]
adapter = r'''
const demoKey='delavnica-predogled-v22';
const demoSeeds=__SEEDS__;
let demoState;
try{demoState=JSON.parse(localStorage.getItem(demoKey));}catch{}
if(!demoState||!Array.isArray(demoState.jobs))demoState={jobs:structuredClone(demoSeeds),events:[],actor:'Predogled'};
function saveDemo(){try{localStorage.setItem(demoKey,JSON.stringify(demoState));}catch{}}
async function api(path,method='GET',body){
 const stamp=new Date().toISOString();
 if(path==='/api/me')return {actor:demoState.actor||'Predogled'};
 if(path==='/api/login'){demoState.actor=body.actor;saveDemo();return {actor:body.actor};}
 if(path==='/api/logout')return {ok:true};
 if(path==='/api/jobs'&&method==='GET')return {jobs:structuredClone(demoState.jobs)};
 if(path.endsWith('/history'))return {events:demoState.events.filter(e=>e.job_id===path.split('/')[3]).slice().reverse()};
 const log=(j,field,old,value)=>demoState.events.push({job_id:j.id,field,old_value:String(old),new_value:String(value),actor:demoState.actor,at:stamp});
 if(path==='/api/jobs'&&method==='POST'){
  const id=Array.from(crypto.getRandomValues(new Uint8Array(12)),b=>b.toString(16).padStart(2,'0')).join('');
  const j={id,version:1,created:stamp,updated:stamp,...Object.fromEntries(fields.map(k=>[k,'waiting'])),sheet:'na',extras:[],archived:false,...body};
  for(const [stage,shipping] of shipmentPairs){if(j[stage]==='na')j[shipping]='na';else if(j[shipping]==='na')j[shipping]='waiting';}
  j.archived=allShipped(j);
  demoState.jobs.unshift(j);log(j,'created','',j.code);saveDemo();return structuredClone(j);
 }
 const id=path.split('/')[3],j=demoState.jobs.find(j=>j.id===id);
 if(method==='PATCH'&&j){
  if(body.version!==j.version){const e=new Error('Nalog je medtem spremenjen. Odpri ga znova.');e.status=409;throw e;}
  const patch={...body};delete patch.version;
  for(const [text,status] of [['anchors','anchors_status'],['small_material','small_material_status'],['caps','caps_status'],['subcaps','subcaps_status']])if(text in patch&&patch[text]!==j[text]&&(j[status]==='done'||(['caps','subcaps'].includes(text)&&j[status]==='na'&&patch[text]))&&!(status in patch))patch[status]='waiting';
  for(const [preparation,shipping] of shipmentPairs)if(preparation in patch&&patch[preparation]!==j[preparation]&&!['done','na'].includes(patch[preparation])&&j[shipping]==='done'&&!(shipping in patch))patch[shipping]='waiting';
  const mixed={...j,...patch};for(const [enabled,phases,shipping] of [['with_windows',windowPhases,'windows_dispatch'],['with_doors',doorPhases,'doors_dispatch']]){if(!mixed[enabled]){for(const k of [...phases,shipping])patch[k]='na';}else{if(!j[enabled])for(const k of phases)if(!(k in patch)&&mixed[k]==='na')patch[k]='waiting';if(mixed[shipping]==='na')patch[shipping]='waiting';if(phases.some(k=>k in patch&&patch[k]!==j[k]&&!['done','na'].includes(patch[k]))&&j[shipping]==='done'&&!(shipping in patch))patch[shipping]='waiting';}}
  const next={...j,...patch};
  for(const [stage,shipping] of shipmentPairs){if(next[stage]==='na'&&next[shipping]!=='na')patch[shipping]='na';else if(next[stage]!=='na'&&next[shipping]==='na')patch[shipping]='waiting';}
  if(patch.archived===false&&j.archived&&allShipped(j))patch.dispatch='waiting';
  if(['dispatch','with_windows','windows_dispatch',...windowPhases,'with_doors','doors_dispatch',...doorPhases,'extras',...shipmentPairs.flatMap(([stage,shipping])=>[stage,shipping])].some(k=>k in patch)){const n={...j,...patch};patch.archived=allShipped(n);}
  for(const [k,v]of Object.entries(patch))if(j[k]!==v){log(j,k,j[k],v);j[k]=v;}
  j.version++;j.updated=stamp;saveDemo();return structuredClone(j);
 }
 throw new Error('Ta možnost ni del predogleda.');
}
'''.replace('__SEEDS__', json.dumps(seeds, ensure_ascii=False))

if __name__ == '__main__':
    html = (ROOT / 'static/index.html').read_text()
    css = (ROOT / 'static/style.css').read_text()
    js = (ROOT / 'static/app.js').read_text()
    start, end = js.index('async function api('), js.index('function showLogin(')
    js = js[:start] + adapter + js[end:]
    js += "\n$('#resetDemo').addEventListener('click',()=>{if(confirm('Ponastavim izmišljene primere?')){try{localStorage.removeItem(demoKey);}catch{}location.reload();}});\n"
    html = html.replace('<link rel="stylesheet" href="style.css">', '<style>' + css + '</style>')
    html = html.replace('<script src="app.js" defer></script>', '')
    html = html.replace('<body>', '<body><aside style="background:#fff0cf;color:#725318;padding:12px 20px;font:12px/1.6 system-ui;text-align:center"><strong>PREDOGLED · IZMIŠLJENI PRIMERI</strong> — Spremembe so samo v tem brskalniku. Za skupno uporabo namesti aplikacijo na strežnik. <button id="resetDemo" type="button" style="border:1px solid #c7ad75;border-radius:5px;background:transparent;padding:5px 9px;margin-left:10px;color:inherit">Ponastavi primere</button></aside>')
    html = html.replace('<title>Delavnica · Pregled nalogov</title>', '<title>Delavnica · Interaktivni predogled</title>')
    html = html.replace('</body>', '<script>' + js + '</script></body>')
    (ROOT / 'predogled.html').write_text(html)
    print('Ustvarjen predogled.html')
