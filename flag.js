// "That broke it": one press in a game or story notes which sounds were playing, how far off, and where you stood.
// import {flag} from './flag.js'; const f=flag('stand-to'); f.played('gate-shut-1',{metres:12}); on a button: f.broke(); f.text() gives notes to paste into a chat.
export function flag(place,{keep=6,seconds=4,store=globalThis.localStorage,now=()=>Date.now()}={}){
  const key='sound-flags-'+place,recent=[];let log=[];try{log=JSON.parse(store?.getItem(key)||'[]')}catch{}
  const save=()=>{try{store?.setItem(key,JSON.stringify(log.slice(-200)))}catch{}};
  return {
    played(id,about={}){recent.push({id,at:now(),...about});if(recent.length>40)recent.shift()},
    broke(where={}){const t=now(),heard=recent.filter(r=>t-r.at<=seconds*1000).slice(-keep).reverse().map(({at,...r})=>({...r,ago:+((t-at)/1000).toFixed(1)}));const e={when:new Date(t).toISOString(),...where,heard};log.push(e);save();return e},
    all:()=>log.slice(),clear(){log=[];save()},
    text:()=>`Sound flags, ${place}\n`+log.map(e=>`${e.when.slice(0,16)}: ${e.heard.length?e.heard.map(h=>`${h.id}${h.metres!=null?` at ${Math.round(h.metres)} m`:''}, ${h.ago} s before`).join('; '):'nothing playing'}`).join('\n')}}
