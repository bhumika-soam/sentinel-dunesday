import {useEffect,useState} from 'react'; import {createRoot} from 'react-dom/client'
import Landing from './Landing'; import Console from './Console'; import './style.css'
function App(){const [h,set]=useState(location.hash)
 useEffect(()=>{const f=()=>set(location.hash);addEventListener('hashchange',f);return()=>removeEventListener('hashchange',f)},[])
 return h==='#console'?<Console/>:<Landing/>}
createRoot(document.getElementById('root')).render(<App/>)
