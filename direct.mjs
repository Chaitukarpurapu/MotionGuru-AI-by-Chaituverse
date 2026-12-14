import {readFileSync} from 'node:fs'
const catalog=JSON.parse(readFileSync(new URL('moves/catalog.json',import.meta.url)))
const [, ,command,...args]=process.argv
function fail(message){console.error(message);process.exit(1)}
if(command==='find'&&args.length){
 const matches=catalog.filter(row=>args.join(' ').toLowerCase().split(/\s+/).every(term=>row.join(' ').toLowerCase().includes(term)))
 if(!matches.length)fail('Try a short keyword like chuttu, push or highlight.')
 for(const [id,name,en,te] of matches)console.log(id,name,'—',en,te)
}else if(command==='brief'&&args.length>=2){
 const [title,...codes]=args
 const rows=codes.map(code=>catalog.find(row=>row[0]===code.toUpperCase())||fail('Unknown move '+code))
 console.log('# MotionGuru · '+title+'\n\nVertical 9:16. Preserve the subject and keep captions legible.')
 rows.forEach(([id,name,,,spec],i)=>console.log('\n## '+2*i+'–'+(2*i+2)+' s · '+id+' · '+name+'\n\n'+spec))
}else fail('Use node direct.mjs find chuttu or node direct.mjs brief "My title" C06 T01')
