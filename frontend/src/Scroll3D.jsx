import {useEffect,useRef,useState} from 'react'
import topo from "../../contracts/topology.json";

const R=a=>[220*Math.cos(a*Math.PI/3),220*Math.sin(a*Math.PI/3)]
const POS={N1:R(0),N2:R(1),N3:R(2),N4:R(3),N5:[0,0],N6:R(4),N7:R(5),N8:[-210,-340]}
const WIT=['N2','N6','N3']
const INK='#ECEFF4',DIM='#8A93A3',LINE='#242A34',AMB='#D97706',RED='#DC2626'
const clamp=v=>Math.max(0,Math.min(1,v))

function draw(ctx,w,h,p,time,still,ex){
 ctx.clearRect(0,0,w,h)
 const s=Math.min(3.999,p*4),st=Math.floor(s),t=s-st
 const yaw=still?.5:ex?time/7000:.3+p*3.6, pitch=still||ex?.65:[.95,.45,.75,1.1][st]+([.95,.45,.75,1.1][Math.min(3,st+1)]-[.95,.45,.75,1.1][st])*clamp((t-.6)/.4)
 const e=ex?0:st===1?clamp(t*2):st===2?1-clamp(t*3):0
 const pos=id=>POS[id].map(v=>v*(1+.7*e))
 const wide=w>760, zoom=ex?Math.min(w/900,h/500):Math.min(w/(wide?850:600),h/640)*(still?1:1+.18*Math.sin(p*Math.PI))/(1+.35*e)
 const cx=!ex&&wide?w*.64:w/2, cy=ex?h*.53:wide?h*.54:h*.38
 const P=(x,y,z)=>{const X=x*Math.cos(yaw)-z*Math.sin(yaw),Z=x*Math.sin(yaw)+z*Math.cos(yaw)
  const Y=y*Math.cos(pitch)+Z*Math.sin(pitch),D=Z*Math.cos(pitch)-y*Math.sin(pitch),k=900/(900+D)*zoom
  return [cx+X*k,cy-Y*k,D,k]}
 const path=pts=>{ctx.beginPath();pts.forEach((q,i)=>i?ctx.lineTo(q[0],q[1]):ctx.moveTo(q[0],q[1]))}
 const line=(a,b,c,wd,al=1)=>{ctx.globalAlpha=al;ctx.strokeStyle=c;ctx.lineWidth=wd;path([a,b]);ctx.stroke();ctx.globalAlpha=1}
 for(let i=-400;i<=400;i+=80){line(P(i,0,-400),P(i,0,400),LINE,1);line(P(-400,0,i),P(400,0,i),LINE,1)}

 const cut=st===3?clamp(t*2):0
 const seen=ex?ex.n:st===2?Math.min(3,1+Math.floor(t*3.3)):st===3?3:0
 const high=id=>id==='N5'?110*(1-.8*cut):60
 const top=id=>P(pos(id)[0],high(id),pos(id)[1])

 topo.links.forEach(([a,b],i)=>{
  const bad=a==='N5'||b==='N5', other=a==='N5'?b:a
  const wit=bad&&(WIT.indexOf(other)>-1&&WIT.indexOf(other)<seen), pair=st===1&&bad&&other==='N6'
  const mix=f=>[A[0]+(B[0]-A[0])*f,A[1]+(B[1]-A[1])*f]
  const A=top(a),B=top(b),col=wit?(ex&&ex.n<ex.need?AMB:RED):pair?AMB:'#4a5366',wd=wit||pair?3.5:1.5
  if(e>.02){
   ;[[A,.5-.16*e,a],[B,.5+.16*e,b]].forEach(([from,f,owner])=>{const liar=owner==='N5',q=mix(f),end=[q[0],q[1]+(liar?22*e:0)],c=liar?RED:bad?AMB:DIM
    line(from,end,c,bad?3:1.5);ctx.fillStyle=c;ctx.fillRect(end[0]-5,end[1]-5,10,10)})
  }else if(bad&&cut){const g=.5*(1-cut)
   line(A,mix(g),col,wd,1-cut*.7);line(mix(1-g),B,col,wd,1-cut*.7)}
  else line(A,B,cut>.5?'#22C55E':col,cut>.5?3:wd)
  if(!still&&e<.1&&!(bad&&cut>.1)){const f=(time/(pair?1100:2600)+i*.17)%1
   ctx.fillStyle=pair?AMB:wit?RED:DIM;ctx.beginPath();ctx.arc(A[0]+(B[0]-A[0])*f,A[1]+(B[1]-A[1])*f,pair?6:3,0,7);ctx.fill()}
 })

 topo.nodes.map(id=>({id,d:P(pos(id)[0],0,pos(id)[1])[2]})).sort((a,b)=>b.d-a.d).forEach(({id})=>{
  const [x,z]=pos(id),H=high(id),r=id==='N5'?34:24
  const isBad=id==='N5'&&(ex?ex.n>=ex.need:st>0||t>.45), isWit=WIT.indexOf(id)>-1&&WIT.indexOf(id)<seen
  const col=isBad?RED:isWit||(st===1&&id==='N6')||(ex&&ex.n&&id==='N5')?AMB:'#596377'
  const c=[[-r,-r],[r,-r],[r,r],[-r,r]].map(([i,j])=>[P(x+i,0,z+j),P(x+i,H,z+j)])
  const faces=c.map((a,i)=>{const b=c[(i+1)%4];return {q:[a[0],b[0],b[1],a[1]],d:a[0][2]+b[0][2],i}}).sort((a,b)=>b.d-a.d)
  faces.push({q:c.map(v=>v[1]),i:4})
  faces.forEach(f=>{path(f.q);ctx.closePath();ctx.fillStyle='#14181E';ctx.fill()
   ctx.globalAlpha=[.3,.5,.3,.5,.85][f.i];ctx.fillStyle=col;ctx.fill();ctx.globalAlpha=1;ctx.strokeStyle=col;ctx.lineWidth=1.5;ctx.stroke()})
  const q=P(x,H+22,z);ctx.font='600 13px "IBM Plex Mono",monospace';ctx.textAlign='center';ctx.fillStyle=INK;ctx.fillText(id,q[0],q[1])
 })

 if(ex)return
 const tag=(id,text,c,lift)=>{const q=P(pos(id)[0],high(id)+lift,pos(id)[1]);ctx.font='13px "IBM Plex Mono",monospace'
  const m=ctx.measureText(text).width+16,x=Math.max(4,Math.min(w-m-4,q[0]-m/2))
  ctx.fillStyle='#0D0F12';ctx.fillRect(x,q[1]-17,m,26);ctx.strokeStyle=c;ctx.lineWidth=1;ctx.strokeRect(x,q[1]-17,m,26)
  ctx.fillStyle=c;ctx.textAlign='left';ctx.fillText(text,x+8,q[1])}
 if(st===0)tag('N5','N5 reports: OK',t>.45?RED:INK,75)
 if(st===1){tag('N5','N5: sent nothing',INK,85);tag('N6','N6: got a command',AMB,60)}
 if(st===2)tag('N5',`witnesses=${seen} → ${seen>1?'COMPROMISED':'DISPUTED'}`,seen>1?RED:AMB,85)
 if(st===3)tag('N5',cut<1?'cut approved':'N5 isolated · 5/5 services up',RED,85)
}

export default function Scroll3D({steps}){
 const box=useRef(),cv=useRef(),[active,set]=useState(0)
 useEffect(()=>{const el=cv.current,ctx=el.getContext('2d'),still=matchMedia('(prefers-reduced-motion: reduce)').matches
  let raf,p=null,w=0,h=0
  const loop=time=>{raf=requestAnimationFrame(loop)
   const r=box.current.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return
   const goal=clamp(-r.top/Math.max(1,r.height-innerHeight));p=p===null||still?goal:p+(goal-p)*.1
   const d=Math.min(2,devicePixelRatio||1)
   if(w!==el.clientWidth||h!==el.clientHeight){w=el.clientWidth;h=el.clientHeight;el.width=w*d;el.height=h*d}
   ctx.setTransform(d,0,0,d,0,0);draw(ctx,w,h,p,time,still);set(Math.min(3,Math.floor(p*4)))}
  raf=requestAnimationFrame(loop);return()=>cancelAnimationFrame(raf)},[])
 return <section ref={box} className="relative h-[500vh] border-b border-line">
  <div className="sticky top-0 h-screen overflow-hidden">
   <canvas ref={cv} className="w-full h-full block" role="img" aria-label="3D network that rotates and splits each link into two records. Three peers contradict N5, which is cut off while services stay up."/>
   <div className="stack">{steps.map(([title,text],i)=><article key={title} className={'card'+(i===active?' on':i<active?' past':'')}>
    <p className="font-mono text-xs text-signal mb-3">{i+1} of {steps.length}</p>
    <h2 className="text-4xl md:text-5xl mb-4">{title}</h2><p className="text-dim">{text}</p></article>)}</div>
  </div></section>}
