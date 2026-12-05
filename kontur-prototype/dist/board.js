function drawBoard(canvas,step){
const w=800,h=416,d=Math.min(devicePixelRatio||1,2);canvas.width=w*d;canvas.height=h*d;const c=canvas.getContext('2d');c.scale(d,d);
function box(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function path(points,color,width=1,fill=false){c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.strokeStyle=color;c.lineWidth=width;if(fill){c.closePath();c.fillStyle=color;c.fill()}else c.stroke()}
function label(s,x,y,size=12,color='#d9ddbd'){c.font=size+'px "Courier New",monospace';c.fillStyle=color;c.fillText(s,x,y)}
function circ(x,y,r,color){c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill()}
for(let i=26;i<w-20;i+=12){box(i,17,1,i%24===2?8:4,'#83949a')}for(let i=36;i<h-18;i+=12)box(16,i,5,1,'#83949a');
const outline=[[157,88],[182,63],[604,63],[630,89],[630,313],[607,336],[184,336],[157,309]];
path(outline.map(([x,y])=>[x,y+7]),'#142c30',1,true);path(outline,'#427368',1,true);path([...outline,outline[0]],'#9cafa0',2);
for(let k=0;k<14;k++){let x=188+k*7,y=115+k*7;path([[x,99],[x,y],[x+20,y+20],[345,y+20],[368,y+43]],'#669383',2);circ(368,y+43,2,'#c0b981')}
for(let k=0;k<9;k++){let y=157+k*8;path([[425,y],[465,y],[488,y+23],[545,y+23],[563,y+41]],'#709988',2);circ(563,y+41,2,'#c7b990')}
for(let [x,y] of [[181,88],[605,88],[181,311],[605,311]]){circ(x,y,10,'#c7b583');circ(x,y,5,'#233d42')}
function ic(x,y,w,h,n){for(let i=0;i<n;i++){box(x-6,y+4+i*(h-4)/n,7,3,'#bab8a9');box(x+w,y+4+i*(h-4)/n,7,3,'#bab8a9')}box(x,y,w,h,'#283734');box(x+2,y+2,w-4,2,'#657167');circ(x+6,y+6,2,'#859788')}
ic(348,150,72,52,12);label('PD 3.1',357,180,12);ic(461,246,42,43,7);
for(let j=0;j<7;j++){box(211+j*19,271,12,7,'#c4c2ac');box(214+j*19,271,6,7,'#404844')}
for(let [x,y] of [[500,114],[549,114],[546,275]]){circ(x,y+3,21,'#283d37');circ(x,y,19,'#b6baaa');circ(x,y,15,'#9ba69b');path([[x-10,y],[x+10,y]],'#6a7d73',2);path([[x,y-10],[x,y+10]],'#6a7d73',2)}
box(598,171,46,50,'#afb5ab');box(621,175,24,42,'#526564');box(636,178,10,35,'#283936');box(187,117,42,47,'#364f4a');box(192,119,31,42,'#61766d');
box(243,209,48,20,'#c6c6af');if(step!==5&&step!==6){box(250,209,34,20,'#d0b880');label('5A',258,224,13,'#384d40')}else box(251,209,32,20,'#417066');
label('F1',246,201);label('U1',346,143);label('C4',491,148);label('КТ–100 / REV. B',317,310,15);label('USB–C',569,236,10);
path([[176,145],[120,145],[99,123],[42,123]],'#a1b0ae');label('Вход',42,115);path([[632,193],[688,193],[706,173],[755,173]],'#a1b0ae');label('USB-C',706,165);

}

