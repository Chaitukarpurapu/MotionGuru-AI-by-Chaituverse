const fs=require('fs'),{createCanvas}=require('@napi-rs/canvas'),{once}=require('events')
const paint=require("./moves/draw.js")
let rows=JSON.parse(fs.readFileSync('moves/catalog.json')),screen=createCanvas(720,1280),c=screen.getContext('2d'),tile=createCanvas(640,360),ctx=tile.getContext('2d')
function text(x,y,msg,size,color='white'){c.fillStyle=color;c.font='bold '+size+'px DejaVu Sans';c.fillText(msg,x,y)}
;(async()=>{for(let i=0;i<24;i+=3)for(let j=0;j<96;j++){
 c.fillStyle='#091114';c.fillRect(0,0,720,1280)
 text(40,65,'MotionGuru.',40);text(449,62,'MOVE LIBRARY   0'+(1+i/3),20,'#7affcd')
 for(let k=0;k<3;k++){
 let [id,n,en,te]=rows[i+k],y=100+376*k
 paint(ctx,id,Math.min(1,j/74))
 c.fillStyle="#111c22";c.fillRect(40,y,640,264);c.drawImage(tile,125,y,470,264)
 text(42,y+304,id,23,'#7affcd');text(114,y+304,n,31)
 let sz=20;c.font='bold 20px DejaVu Sans';sz=Math.min(sz,Math.floor(20*630/c.measureText(te).width));text(42,y+338,te,sz,'#bbcbca')
 }
 c.fillStyle='#7affcd';c.fillRect(40,1240,640*(j+1)/96,4)
 if(!process.stdout.write(screen.data()))await once(process.stdout,'drain')
}})()
