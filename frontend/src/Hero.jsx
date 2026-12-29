import {useEffect,useRef,useState} from 'react'

const KEYS=[['N2','N2 never sent order #42'],['N6','N6 got a command N5 denies'],['N3','N3 got a command N5 denies']]
const STATE=[['Sweep the screen. Then turn a key.','#8A93A3'],['1 witness: disputed. Blame nobody yet.','#D97706'],['2 witnesses: compromised, if the model agrees.','#F87171'],['3 witnesses: compromised. Nowhere left to hide.','#F87171']]
const TRUTH=['FIRE ORDER → N6','FORGED #42 "from N2"','HIDDEN CMD → N3','LOG REWRITTEN']

function Wall({lie}){
 return <div className={'wall '+(lie?'lie':'truth')} aria-hidden="true">
  <div className="logs">{Array.from({length:72},(_,i)=><span key={i}>N5 02:{String(10+(i*7)%50)}:{String(10+(i*13)%50)} {lie?'heartbeat OK':TRUTH[(i*5+(i>>2))%4]}</span>)}</div>
  <p className="big">{lie?<>All systems<br/>normal.</>:<>N5 is<br/>lying.</>}</p></div>}

export default function Hero({bench}){
 const box=useRef(),touched=useRef(0),[n,setN]=useState(0)
 const aim=(x,y)=>{box.current.style.setProperty('--x',x+'px');box.current.style.setProperty('--y',y+'px')}
 const move=e=>{const r=box.current.getBoundingClientRect();touched.current=performance.now();aim(e.clientX-r.left,e.clientY-r.top)}
 useEffect(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return
  let raf
  const drift=t=>{raf=requestAnimationFrame(drift);const b=box.current
   if(!touched.current||t-touched.current>3000)aim(b.clientWidth*(.5+.2*Math.sin(t/1700)),b.clientHeight*(.5+.07*Math.sin(t/1100)))}
  raf=requestAnimationFrame(drift);return()=>cancelAnimationFrame(raf)},[])
 return <section className="hero border-b border-line">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@900&display=swap"/>
  <h1 className="sr-only">One node is lying. Ask the others.</h1>
  <div ref={box} className="stage" onPointerMove={move} onPointerDown={move} style={{'--r':['220px','260px','330px','150%'][n]}}>
   <Wall lie/><Wall/></div>
  <div className="hazard"/>
  <div className="px-6 py-5 max-w-6xl mx-auto">
   <p className="font-mono text-sm mb-4" role="status" style={{color:STATE[n][1]}}>{STATE[n][0]}</p>
   <div className="grid sm:grid-cols-3 gap-3">{KEYS.map(([id,says],i)=><button key={id} className="key" aria-pressed={i<n} onClick={()=>setN(n===i+1?i:i+1)}>
     <span className="dial"><i/></span><span><b>Witness {id}</b><small>{i<n?says:'Turn key to hear it'}</small></span></button>)}</div>
   <div className="flex flex-wrap gap-6 items-center mt-5 font-mono text-xs text-dim">
    <a href="#console" className="btn border-signal text-signal">Open the console</a><span>Simulated grid. {bench}</span></div>
  </div></section>}
