import {readFileSync,writeFileSync} from 'node:fs'
const load=f=>readFileSync(new URL('moves/'+f,import.meta.url),'utf8')
const rows=JSON.parse(load('catalog.json'))
if(new Set(rows.map(r=>r[0])).size!==rows.length||rows.some(r=>r.length!==6||r.some(s=>typeof s!=='string'||!s.trim())))throw Error('Invalid catalog')
writeFileSync(new URL('index.html',import.meta.url),load('page.html').replace('/*CATALOG*/',()=>JSON.stringify(rows).replaceAll('<','\\u003c')).replace('/*DRAW*/',()=>load('draw.js')))
