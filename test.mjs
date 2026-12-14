import {readFileSync} from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const page=readFileSync('index.html','utf8')
const scripts=[...page.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1])
const context=new Proxy({canvas:{getBoundingClientRect:()=>({top:0,bottom:300})},measureText:()=>({width:120})},{get(o,k){return o[k]??((...a)=>{assert(!a.some(Number.isNaN))})}})
function element(){
 const children=[]
 return {children,value:'',selectedIndex:0,append(...v){children.push(...v)},replaceChildren(...v){children.splice(0,children.length,...v)},querySelector:()=>element(),getContext:()=>context,getBoundingClientRect:()=>({top:0,bottom:300}),get lastChild(){return element()},setAttribute(){}}
}
const nodes={}
const env=vm.createContext({document:{createElement:element,getElementById:k=>nodes[k]??=element()},requestAnimationFrame(){},innerHeight:1000,matchMedia:()=>({matches:false})})
for(const js of scripts)vm.runInContext(js,env)
const run=s=>vm.runInContext(s,env)
assert.equal(run('views.length'),24)
for(const [q,id] of [['chuttu','C06'],['camera closer','C03'],['venakala','T06'],['#M04','M04']]){
 nodes.query.value=q;nodes.query.oninput()
 assert(run('views.some(([r])=>r[0]==="'+id+'")'))
}
run('views[0][2].onclick()')
nodes.filters.children[1].onclick()
nodes.query.value='C08';nodes.query.oninput()
run('views[0][2].onclick()')
nodes.duration.value='1.5';nodes.duration.oninput()
assert.match(nodes.output.value,/1.50–3.00 s · C08/)
nodes.picks.children[0].onclick()
assert(!nodes.output.value.includes('M04'))
nodes.reset.onclick()
assert(nodes.save.disabled)
nodes.filters.children[0].onclick()
nodes.query.value='';nodes.query.oninput()
nodes.language.selectedIndex=1;nodes.language.onchange()
for(let i=0;i<=100;i+=5){nodes.seek.value=i;nodes.seek.oninput()}
console.log('Passed 24 previews, search, filters, language toggle, scrubbing, timing and selection checks.')
