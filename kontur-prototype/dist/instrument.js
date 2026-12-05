// Draw the bench in the same coordinate space as its interaction targets.
function paintBench(canvas,step,selected){
 const w=1120,h=620,scale=Math.min(2,devicePixelRatio||1);
 canvas.width=w*scale;canvas.height=h*scale;
 const c=canvas.getContext('2d');c.scale(scale,scale);
 const rect=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
 const poly=(points,color)=>{c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fillStyle=color;c.fill()};
 const circle=(x,y,r,color)=>{c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fillStyle=color;c.fill()};
 const txt=(s,x,y,size,color,font='Arial')=>{c.font=size+'px '+font;c.fillStyle=color;c.fillText(s,x,y)};
 function cable(start,points,color,width){c.beginPath();c.moveTo(...start);for(const p of points)c.bezierCurveTo(...p);c.lineWidth=width;c.lineCap='round';c.strokeStyle=color;c.stroke()}
 function screw(x,y){circle(x,y,5,'#53615b');rect(x-3,y-1,6,2,'#253933')}
 rect(0,0,w,h,'#7e8474');rect(10,10,1100,600,'#344f4d');rect(15,16,1090,590,'#4b6762');
 let seed=29;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 for(let i=0;i<7500;i++)rect(16+rnd()*1085,17+rnd()*586,1+rnd()*2,1,rnd()>.5?'#516e67':'#49645f');
 for(let i=0;i<94;i++)rect(38+i*11,585,1,i%5===0?12:5,'#b2b6a1');
 for(let i=0;i<9;i++)txt(String(i*5),35+i*110,581,9,'#c0c4af','monospace');
 // The job ticket is taped to the work mat.
 c.save();c.translate(58,39);c.rotate(-.027);
 rect(2,3,326,76,'#495f56');poly([[0,0],[326,0],[326,71],[319,76],[0,76]],'#ded6bc');
 rect(122,-7,82,16,'#c2b68e');txt('НАРЯД   014',13,25,13,'#6e634c','monospace');
 txt('GaN 100 Вт  /  Вера',13,52,22,'#303c33','Georgia');c.restore();
 // PCB using the game's component layout.
 const board=document.createElement('canvas');drawBoard(board,[4,5].includes(step)?5:1);
 const d=board.width/800;c.drawImage(board,150*d,58*d,503*d,291*d,83,178,562,325);
 const fx=83+(267-150)*562/503,fy=178+(219-58)*325/291;
 const mode=selected==='Мультиметр'||step>=3;
 const tested=step>=3;
 // Rubber boot, recessed display, printed dial and recessed jack sockets.
 const mx=770,my=78;c.save();c.translate(mx,my);
 poly([[17,0],[217,0],[235,21],[235,318],[218,340],[12,340],[0,325],[0,18]],'#172e2d');
 poly([[16,3],[215,3],[228,20],[228,313],[213,331],[16,331],[6,318],[6,17]],'#b18a45');
 poly([[22,14],[207,14],[216,24],[216,304],[204,317],[24,317],[16,307],[16,21]],'#384744');
 for(let i=0;i<5;i++){rect(4,90+i*17,8,8,'#8d713c');rect(222,90+i*17,8,8,'#8d713c')}
 txt('МТ–14',29,42,19,'#e5e3d0','monospace');txt('МУЛЬТИМЕТР',119,41,11,'#d2d3bd','monospace');
 rect(28,55,176,74,'#1c2a26');rect(32,59,168,66,'#a4af8c');
 txt(tested?'OL':mode?'0.00':'    ',48,111,46,'#2d392a','monospace');txt(mode?'Ω':'ВЫКЛ',158,77,12,'#3c493b','monospace');
 const kx=115,ky=212;circle(kx,ky,51,'#293734');circle(kx,ky,45,'#485550');
 for(let i=0;i<11;i++){let a=(-155+i*25)*Math.PI/180;rect(kx+55*Math.cos(a),ky+55*Math.sin(a),3,3,'#c7c8af')}
 txt('ВЫКЛ',52,171,10,'#d2d6bf');txt('Ω',149,162,17,'#f4cf73');txt('V',176,204,15,'#dddcc9');
 c.save();c.translate(kx,ky);c.rotate(mode?.62:-.7);
 poly([[-12,-35],[11,-35],[18,26],[7,37],[-15,31]],'#1c2a28');rect(-3,-31,6,17,'#e9c277');c.restore();
 txt('COM',45,283,11,'#e1e0cb','monospace');txt('V Ω',156,283,11,'#e1e0cb','monospace');
 circle(61,302,12,'#151f1e');circle(173,302,13,'#9a4736');circle(173,302,8,'#3e2723');c.restore();
 const onPart=tested&&step===3;
 function lead(jack,tip,red){const [jx,jy]=jack,[tx,ty]=tip;const col=red?'#ad4b3d':'#25322f';
 cable([jx,jy],[[jx+24,528,jx-140,560,jx-195,497],[jx-265,419,tx+76,ty+115,tx+53,ty+65]],'#374e47',8);
 cable([jx,jy],[[jx+24,525,jx-140,557,jx-195,494],[jx-265,416,tx+76,ty+112,tx+53,ty+62]],col,6);
 c.save();c.translate(tx,ty);c.rotate(-.7);poly([[0,0],[2,0],[3,25],[-2,25]],'#d4d7c4');rect(-6,23,13,50,col);rect(-9,28,19,5,red?'#c25f48':'#424f48');c.restore()}
 lead([831,380],onPart?[fx-24,fy]:[575,372],false);lead([943,380],onPart?[fx+24,fy]:[631,332],true);
 if([2,3,5].includes(step)){let x=fx-35,y=fy-19;for(let [i,j] of [[0,0],[1,0],[0,1],[1,1]]){rect(x+i*70-(i?9:0),y+j*38,10,2,'#f6d37d');rect(x+i*70,y+j*38-(j?8:0),2,10,'#f6d37d')}}
 // Spool of desoldering braid and the spare component tray.
 circle(467,91,35,'#304542');circle(467,87,35,'#b49871');for(let r=31;r>12;r-=3){c.beginPath();c.arc(467,87,r,0,Math.PI*2);c.strokeStyle='#88694b';c.lineWidth=1;c.stroke()}circle(467,87,8,'#324944');cable([478,117],[[499,139,525,119,535,127]],'#bc9a75',4);txt('Оплётка',432,148,14,'#e1e2d0');
 rect(563,52,118,68,'#334944');rect(567,56,110,60,'#879286');rect(572,61,100,49,'#6e7d70');if(step===5){rect(609,80,25,10,'#c2c5b3');rect(613,80,17,10,'#ceb878')}txt('Лоток F1',580,148,14,'#e1e2d0');
 txt('ПРОЗВОНКА',804,444,12,'#d3dbc8','monospace');screw(29,30);screw(1090,30);screw(29,586);screw(1090,586);
}
