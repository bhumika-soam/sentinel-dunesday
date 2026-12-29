import {useEffect} from 'react'
import Hero from './Hero'
import Scroll3D from './Scroll3D'
import Drill from './Drill'
const RESULTS=null // after B's eval/results.md: {runs:200,caught:'..%',false:'..%',model:'..%'}
const STEPS=[['One node is lying','N5 is hijacked. It also owns its own log, so it keeps reporting OK.'],
['Split every message','The sender keeps one record and the receiver keeps another. N5 can only rewrite its own half.'],
['Ask the witnesses','One clash is a dispute. N6, N3 and N2 all contradict N5, so it is compromised.'],
['Cut with care','You approve, and N5 is isolated. All five critical services still have a path.']]
export default function Landing(){
 useEffect(()=>{const s=()=>document.documentElement.style.setProperty('--p',scrollY/Math.max(1,document.body.scrollHeight-innerHeight))
  addEventListener('scroll',s,{passive:true});return()=>removeEventListener('scroll',s)},[])
 return <main><div className="bar"/><div className="grid-bg"/>
  <Hero bench={RESULTS?`${RESULTS.runs} runs, caught ${RESULTS.caught}, false alarms ${RESULTS.false}, model alone ${RESULTS.model}.`:'Benchmark not yet measured.'}/>
  <Scroll3D steps={STEPS}/>
  <Drill/>
  <div className="hazard"/>
  <footer className="max-w-6xl mx-auto px-6 py-16">
   <p className="text-4xl md:text-6xl mb-10" style={{fontFamily:"var(--font-display)"}}>Trust no node that can’t prove it.</p>
   <div className="font-mono text-xs text-dim flex flex-wrap gap-6"><a href="#console">Console</a><a href="/.well-known/security.txt">security.txt</a><span>PGP: no key published</span><span>Status: hackathon prototype</span></div></footer></main>}
