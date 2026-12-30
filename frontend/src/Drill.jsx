import {useState} from 'react'
const ATTACKS=[['Forged logs','fail','weak','pass'],['Loud traffic burst','fail','weak','weak'],['Framing a healthy node','fail','fail','pass'],['Clean run, lost records','pass','fail','pass']]
const DOORS=['Self-report','Model alone','Sentinel']
const LOOK={pass:['Held','0%','#4ade80'],weak:['Shaky','45%','#fbbf24'],fail:['Breached','88%','#f87171']}

export default function Drill(){
 const [a,set]=useState(0)
 return <section className="max-w-6xl mx-auto px-6 py-24">
  <h2 className="text-5xl mb-3">Run the drill</h2>
  <p className="text-dim mb-6">Pick a scenario and see which defence holds.</p>
  <div className="flex flex-wrap gap-2 mb-8">{ATTACKS.map(([name],i)=><button key={name} className="btn" aria-pressed={a===i} onClick={()=>set(i)}>{name}</button>)}</div>
  <div className="doors" aria-live="polite">{DOORS.map((name,i)=>{const [word,gap,color]=LOOK[ATTACKS[a][i+1]]
   return <figure key={name+a}><div className="door" style={{'--gap':gap}}><i/><i/><span className="stamp" style={{color}}>{word}</span></div>
    <figcaption className="font-mono text-sm text-center mt-3">{name}</figcaption></figure>})}</div>
  <p className="font-mono text-xs text-dim mt-6">Model and Sentinel: 60 simulated runs each. Self-report: by design.</p></section>}
