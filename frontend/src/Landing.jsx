import {useEffect,useState} from 'react'
const RESULTS=null // after B's eval/results.md: {runs:200,caught:'..%',false:'..%',model:'..%'}
const STEPS=[['Threat surface','A hijacked node also owns its own log. It can report OK while issuing commands.'],
['Ingestion','Every message has two ends. Sentinel collects the sender record and the receiver record separately.'],
['Policy gate','One clash is a dispute. Several independent witnesses make a verdict. A person approves any cut.'],
['Audit trail','Each verdict names the message, both claims and the witnesses, so anyone can check it.']]
const ROWS=[['Forged logs','fail','weak','pass'],['Loud traffic burst','fail','pass','pass'],['Framing a healthy node','fail','weak','pass'],['Clean run with lost records','pass','weak','pass']]
const CLAIMS=[['got order #42 from N2','N2 never sent #42'],['sent nothing to N6','N6 received a command'],['sent nothing to N3','N3 received a command']]
const H=({children})=><h2 className="reveal text-4xl mb-6">{children}</h2>
export default function Landing(){
 const [need,setNeed]=useState(2),[n,setN]=useState(1),[diff,setDiff]=useState(false),[active,setActive]=useState(0)
 useEffect(()=>{const s=()=>document.documentElement.style.setProperty('--p',scrollY/Math.max(1,document.body.scrollHeight-innerHeight))
  addEventListener('scroll',s,{passive:true})
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;e.target.classList.add('on');if(e.target.dataset.i)setActive(+e.target.dataset.i)}),{rootMargin:'0px 0px -40% 0px'})
  document.querySelectorAll('.reveal,[data-i]').forEach(x=>io.observe(x));return()=>{removeEventListener('scroll',s);io.disconnect()}},[])
 const wrap='max-w-6xl mx-auto px-6 py-24 border-b border-line'
 return <main><div className="bar"/><div className="grid-bg"/>
  <section className={wrap+' grid md:grid-cols-[5fr_6fr] gap-12'}><div>
   <p className="font-mono text-xs text-dim">SENTINEL / WITNESS-BASED DETECTION / SIMULATED GRID</p>
   <h1 className="text-6xl my-6">One node is lying. Ask the others.</h1>
   <p className="text-dim mb-8">Sentinel finds a hijacked node by comparing what it claims with what its peers recorded.</p>
   <a href="#console" className="btn border-signal text-signal">Open the console →</a>
   <p className="font-mono text-xs border-y border-line py-3 mt-10">{RESULTS?`${RESULTS.runs} runs · caught ${RESULTS.caught} · false alarms ${RESULTS.false} · model alone ${RESULTS.model}`:'BENCHMARK: not yet measured'}</p></div>
   <div className="bg-panel border border-line font-mono text-xs self-start">
    <div className="flex flex-wrap gap-2 items-center p-3 border-b border-line">EXAMPLE N5 · witnesses needed {[1,2,3].map(k=><button key={k} className="btn" aria-pressed={need===k} onClick={()=>setNeed(k)}>{k}</button>)}</div>
    {CLAIMS.map(([a,b],i)=><button key={a} aria-pressed={i<n} onClick={()=>setN(i<n?i:i+1)} className="grid grid-cols-2 w-full text-left border-b border-line cursor-pointer">
     <span className="p-3">N5: {a}</span><span className={'p-3 border-l border-line '+(i<n?'text-signal':'text-dim')}>{i<n?'≠ '+b:'click to reveal witness'}</span></button>)}
    <p className={'p-3 '+(n>=need?'text-bad':'text-dim')}>witnesses={n} → {n>=need?'COMPROMISED':n?'DISPUTED':'HEALTHY'}</p></div></section>
  <section className={wrap+' grid md:grid-cols-[1fr_2fr] gap-12'}>
   <ol className="font-mono text-sm sticky top-0 self-start py-4 bg-bg">{STEPS.map(([t],i)=><li key={t} className={i===active?'text-signal':'text-dim'}>0{i+1} {t}</li>)}</ol>
   <div>{STEPS.map(([t,d],i)=><article key={t} data-i={String(i)} className="min-h-[55vh]"><H>{t}</H><p className="max-w-prose text-dim">{d}</p></article>)}</div></section>
  <section className={wrap}><H>Specification matrix</H>
   <button className="btn mb-4" aria-pressed={diff} onClick={()=>setDiff(!diff)}>Only rows where model alone differs</button>
   <table className="w-full font-mono text-xs text-left"><thead><tr className="border-b border-line">{['Scenario','Self-report','Model alone','Sentinel'].map(x=><th key={x} className="py-2">{x}</th>)}</tr></thead>
   <tbody>{ROWS.filter(r=>!diff||r[2]!==r[3]).map(r=><tr key={r[0]} className="border-b border-line">{r.map((c,i)=><td key={i} className={'py-3 '+(c==='fail'?'text-bad':c==='weak'?'text-signal':'')}>{c}</td>)}</tr>)}</tbody></table>
   <p className="font-mono text-xs text-dim mt-3">Design targets, not measured results.</p></section>
  <footer className="max-w-6xl mx-auto px-6 py-10 font-mono text-xs text-dim flex flex-wrap gap-6"><a href="#console">Console</a><a href="/.well-known/security.txt">security.txt</a><span>PGP: no key published</span><span>Status: hackathon prototype</span></footer></main>}
