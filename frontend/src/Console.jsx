import {useEffect,useState} from 'react'; import topo from "../../contracts/topology.json";
import samples from "../../contracts/samples.json";
const ENGINE=import.meta.env.DEV?'http://localhost:8000':location.origin,PLANNER=import.meta.env.DEV?'http://localhost:8001':location.origin
const POS={N1:[200,60],N2:[400,60],N3:[500,200],N4:[400,340],N5:[300,200],N6:[200,340],N7:[100,200],N8:[60,370]}
const COLOR={healthy:'#8A93A3',unusual:'#EAB308',disputed:'#D97706',compromised:'#DC2626',contained:'#ECEFF4',ok:'#3a4252',cut:'#242A34'}
const SCEN=['clean','stealth','loud','framing','collusion','risky']
const post=(u,b)=>fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b||{})}).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.json()})
export default function Console(){
 const [live,setLive]=useState(false),[i,setI]=useState(0),[snap,setSnap]=useState(samples[0]),[plan,setPlan]=useState({recommendations:[],services:[]})
 const [sc,setSc]=useState('stealth'),[target,setTarget]=useState('N5'),[confirm,setConfirm]=useState(null),[msg,setMsg]=useState(''),[log,setLog]=useState([]),[ran,setRan]=useState(false)
 useEffect(()=>{if(!live){setSnap(samples[i]);return}
  const ws=new WebSocket(ENGINE.replace(/^http/,'ws')+'/ws');ws.onmessage=e=>setSnap(JSON.parse(e.data));ws.onopen=()=>setMsg('Connected');ws.onclose=ws.onerror=()=>setMsg('Engine not connected on :8000');return()=>{ws.onclose=ws.onerror=null;ws.close()}},[live,i])
 const suspects=snap.nodes.filter(n=>n.status==='compromised').sort((a,b)=>b.risk-a.risk)
 const pick=s=>snap.links.filter(l=>l.state===s).map(l=>[l.a,l.b])
 const body=JSON.stringify({topology:topo,suspects:suspects.map(n=>n.id),disputed_links:pick('disputed'),cut_links:pick('cut')})
 useEffect(()=>{post(PLANNER+'/plan',JSON.parse(body)).then(setPlan).catch(()=>setMsg('Planner not running on :8001'))},[body])
 const key=snap.nodes.filter(n=>n.status!=='healthy').map(n=>n.id+' '+n.status).join(', ')||'all healthy'
 useEffect(()=>setLog(l=>[`t=${snap.tick} ${key}`,...l].slice(0,6)),[key])
 const call=(p,b)=>live?post(ENGINE+p,b).catch(e=>setMsg(e.message)):setMsg('Replay mode: switch to Live to control the engine')
 const approve=r=>{setConfirm(null);if(live)call('/approve',{action:r.action,node:r.node});else if(r.action==='isolate'&&r.node==='N5')setI(3);else setMsg('Replay only has the N5 isolation frame')}
 const box='bg-panel border border-line p-4'
 return <main className="max-w-6xl mx-auto p-4 font-mono text-xs">
  <header className="flex flex-wrap gap-2 items-center mb-3"><a href="#" className="btn">← Sentinel</a>
   <button className="btn" aria-pressed={live} onClick={()=>{setLive(!live);setMsg('')}}>{live?'LIVE ENGINE':'REPLAY: sample data, not live detection'}</button>
   {!live&&['clean','disputed','compromised','contained'].map((x,k)=><button key={x} className="btn" aria-pressed={i===k} onClick={()=>setI(k)}>{x}</button>)}
   {live&&<><select className="btn" value={sc} onChange={e=>{setSc(e.target.value);if(e.target.value==='risky')setTarget('N6')}}>{SCEN.map(x=><option key={x}>{x}</option>)}</select>
    <select className="btn" value={target} onChange={e=>setTarget(e.target.value)}>{topo.nodes.map(x=><option key={x}>{x}</option>)}</select>
    <button className="btn" onClick={()=>{setRan(true);call('/run',{scenario:sc,target,seed:Date.now()%10000})}}>Run</button><button className="btn" onClick={()=>{setRan(false);call('/reset')}}>Reset</button></>}
   <span role="status" className="text-signal">{msg}</span>{live&&!msg.startsWith('Engine')&&<span className={suspects.length?'text-bad':'text-dim'}>{!ran?'IDLE: pick a scenario and click Run':suspects.length?'ACTION NEEDED: approve a response for '+suspects.map(n=>n.id).join(', '):snap.nodes.some(n=>n.status==='contained')?'CONTAINED: nothing more to approve':snap.tick<40?'RUNNING '+snap.tick+'s, please wait':'DONE: no action needed'}</span>}</header>
  <div className="grid md:grid-cols-[3fr_2fr] gap-3">
   <svg viewBox="0 0 560 410" className={box+' w-full'} role="img" aria-label={key}>
    {snap.links.map(l=><line key={l.a+l.b} x1={POS[l.a][0]} y1={POS[l.a][1]} x2={POS[l.b][0]} y2={POS[l.b][1]} stroke={COLOR[l.state]} strokeWidth={l.state==='disputed'?3:1} strokeDasharray={l.state==='cut'?'3 6':undefined}/>)}
    {snap.nodes.map(n=><g key={n.id} transform={`translate(${POS[n.id]})`}><circle r="22" fill="#0D0F12" stroke={COLOR[n.status]} strokeWidth="3"/><text textAnchor="middle" dy="4" fill="#ECEFF4">{n.id}</text></g>)}</svg>
   <div className={box}><b>WHY THIS VERDICT</b>{snap.nodes.filter(n=>n.status!=='healthy').map(n=><p key={n.id}>{n.id} {n.status} · risk {n.risk} · witnesses {n.witnesses.join(' ')||'none'} · anomaly {n.anomaly}</p>)}
    {snap.evidence.map(e=><div key={e.id} className="grid grid-cols-2 border-t border-line py-2 gap-2"><span>{e.claim}</span><span className="text-signal">≠ {e.counter}<br/><small>{e.type} {e.msg_id} t={e.tick}</small></span></div>)}</div>
   <div className={box}><b>RESPONSES</b>{plan.recommendations.map(r=><div key={r.action} className="border-t border-line py-2">{r.action} {r.node} · score {r.score} · threat {r.threat_stopped} · services {r.services_kept}{r.lost.length>0&&<span className="text-bad"> · loses {r.lost.join(', ')}</span>}
     {r.action!=='monitor'&&<button className="btn ml-2" onClick={()=>confirm===r.action?approve(r):setConfirm(r.action)}>{confirm===r.action?'Confirm':'Approve'}</button>}</div>)}{!suspects.length&&<p className="text-dim">No suspect, no action.</p>}</div>
   <div className={box}><b>SERVICES</b>{plan.services.map(s=><p key={s.from+s.to} className={s.up?'':'text-bad'}>{s.from}→{s.to} {s.up?s.path.join(' · '):'DOWN'}</p>)}<b>TIMELINE</b>{log.map((x,k)=><p key={k} className="text-dim">{x}</p>)}</div></div></main>}
