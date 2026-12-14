// Cameras use world space in metres. Frame time runs from 0 to 1.
function paint(c,id,t){
 const pi=Math.PI, tau=pi*2, sin=Math.sin, cos=Math.cos,
 clamp=x=>Math.min(1,Math.max(0,x)),smooth=x=>clamp(x)**2*(3-2*clamp(x)),
 p=smooth(t), mint='#7affcd', white='#f8f6ef', gold='#ffb366', dark='#111c22', violet='#bba1ff'
 const box=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(x,y,w,h)}
 function dot(x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,tau);c.fill()}
 function line(a,b,col,w=2){if(!a||!b)return;c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.moveTo(...a);c.lineTo(...b);c.stroke()}
 function txt(s,x,y,size,col=white){c.font='bold '+size+'px sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillStyle=col;c.fillText(s,x,y)}
 function clip(y,h,cb){c.save();c.beginPath();c.rect(0,y,640,h);c.clip();cb();c.restore()}
 box(0,0,640,360,dark)
 if(id[0]==='C'){
  let x=0,y=1.5,z=-10,yaw=0,pitch=0,f=465,s=0
  switch(id){
   case 'C01':yaw=(p-.5)*.384;break
   case 'C02':pitch=(p-.5)*.279;break
   case 'C03':z+=4.5*p;break
   case 'C04':f*=1+.8*p;break
   case 'C05':x=s=6*t-3;break
   case 'C06':yaw=(p-.5)*1.396;x=-10*sin(yaw);z=-10*cos(yaw);break
   case 'C07':y+=5*p;pitch=Math.atan2(1.5-y,10);break
   case 'C08':z-=6*p;f*=1+.6*p
  }
  function project(X,Y,Z){
   let a=X-x,b=Y-y,d=Z-z,r=a*sin(yaw)+d*cos(yaw),depth=r*cos(pitch)+b*sin(pitch)
   if(depth<.15)return null
   return [320+f*(a*cos(yaw)-d*sin(yaw))/depth,180-f*(b*cos(pitch)-r*sin(pitch))/depth]
  }
  function face(points,color){
   let v=points.map(q=>project(...q));if(v.some(q=>!q))return
   c.fillStyle=color;c.beginPath();v.forEach(q=>c.lineTo(...q));c.closePath();c.fill()
  }
  box(0,0,640,360,'#223342')
  let horizon=180+f*Math.tan(pitch)
  box(0,horizon,640,480,'#122126')
  dot(510-380*yaw,horizon-138,33,gold)
  for(let i=-50;i<=50;i++){
   let h=2+Math.abs(sin(i*23))*6
   face([[i*2,0,18],[i*2,h,18],[i*2+1.9,h,18],[i*2+1.9,0,18]],i%3?'#38525f':'#4b6770')
  }
  for(let i=-24;i<25;i++)for(let j=-9;j<25;j++){
   let a=project(i,0,j);line(a,project(i+1,0,j),'#335058',1);line(a,project(i,0,j+1),'#335058',1)
  }
  function pillar(a,b,h,w,col){
   face([[a-w,0,b],[a+w,0,b],[a+w,h,b],[a-w,h,b]],col)
   let side=x>a?w:-w
   face([[a+side,0,b],[a+side,h,b],[a+side,h,b+2*w],[a+side,0,b+2*w]],'#44787b')
   if(y>h)face([[a-w,h,b],[a+w,h,b],[a+w,h,b+2*w],[a-w,h,b+2*w]],white)
  }
  for(let i=-6;i<=6;i++)pillar(i*4,7,2+cos(i)*.8,.48,violet)
  pillar(s,0,1.85,.64,mint)
  let A=project(s,2.55,0),B=project(s+.57,2.55,0)
  dot(...A,Math.hypot(A[0]-B[0],A[1]-B[1]),gold)
  for(let i of [-1,1])pillar(3.15*i,-3,1.25,.23,white)
  return
 }
 for(let x=20;x<640;x+=30)for(let y=15;y<360;y+=30)dot(x,y,1,'#304146')
 const bounce=u=>1+3*(u-1)**3+2*(u-1)**2
 switch(id){
 case 'M01':dot(320,180,82*Math.max(0,bounce(t)),mint);break
 case 'M02':for(let j=0;j<5;j++){let q=smooth((t-.12*j)/.52);box(121+j*84,250-144*q,60,144*q,[mint,gold,violet,white,mint][j])}break
 case 'M03':dot(320,180,39*smooth(t*3),gold);for(let i=0;i<12;i++){let u=i*tau/12,at=r=>[320+cos(u)*r,180+sin(u)*r];line(at(40+115*p),at(40+115*smooth(t*1.8)),mint,8*(1-t)+.01)}break
 case 'M04':{let at=u=>[65+510*u,244-120*u+43*sin(12*u)];for(let j=1;j<=250*p;j++)line(at((j-1)/250),at(j/250),mint,6);dot(...at(p),11,gold)}break
 case 'M05':txt(Math.round(1280*(1-(1-t)**3)).toLocaleString('en-US'),320,180,115,mint);break
 case 'M06':case 'M07':
  txt('RAW',320,180,100);c.save();c.beginPath()
  if(id==='M06')c.rect(0,0,640*p,360);else c.arc(320,180,370*p,0,tau)
  c.clip();box(0,0,640,360,mint);txt('EDIT',320,180,100,dark);c.restore();break
 case 'M08':for(let i=-1;i<3;i++){let x=320+205*(i-p),w=90-19*Math.min(1,Math.abs(i-p));box(x-w,180-w*1.3,2*w,2.6*w,[gold,mint,violet,white][i+1]);txt('0'+(i+2),x,180,55,dark)}break
 case 'T01':clip(116,125,()=>txt('OPEN',320,320-p*140,110));break
 case 'T02':{let s='Chaituverse'.slice(0,Math.floor(11*t+.01));c.textAlign='left';c.font='bold 68px monospace';c.fillStyle=white;c.fillText(s,70,202);box(74+c.measureText(s).width,143,5,72,mint)}break
 case 'T03':case 'T04':['MAKE','IT','MOVE'].forEach((word,i)=>{
  let active=Math.min(2,Math.floor(3*t))===i&&id==='T04',x=[146,315,484][i]
  if(active){let w=i===1?73:194;box(x-w/2,138,w,84,mint)}
  let u=clamp((t-i*.24)/.52)
  if(id==='T04'||u>0)txt(word,x,id==='T04'?180:180+(i%2?-1:1)*190*(1-bounce(u)),54,active?dark:white)
 });break
 case 'T05':Array.from('SPACE').forEach((v,i)=>txt(v,320+(i-2)*(83+20*p),180,109,mint));break
 case 'T06':txt('STORY',230+180*p,144,126);dot(318,224,66,gold);dot(318,394,135,violet);break
 case 'T07':txt('Focus',320,164,106);line([168,234],[168+304*p,224],gold,11);break
 case 'T08':clip(0,180,()=>txt('CUT',320-480*(1-p),186,160));clip(180,180,()=>txt('CUT',320+480*(1-p),186,160))
 }
}
if(typeof module!=='undefined'&&module.exports)module.exports=paint
