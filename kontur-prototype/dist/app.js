const $=id=>document.getElementById(id);
const tools=['Мультиметр','Оплётка','Запасной F1','Блок питания'];
const glyphs=['Ω','≋','F1','⎓'];
const flow=[
 ['Диагностика','Проверьте F1','Измерьте сопротивление входного предохранителя.',0,'Измерить F1'],
 ['Демонтаж','Снимите предохранитель','Прибор показал обрыв. Снимите припой оплёткой.',1,'Снять F1'],
 ['Снабжение','Закажите замену','В лотке нет запасного предохранителя на 5 А.',null,'Открыть магазин'],
 ['Установка','Установите замену','Предохранитель куплен. Возьмите его из лотка.',2,'Установить F1'],
 ['Проверка','Подайте питание','Проверьте напряжение на выходе USB-C.',3,'Проверить выход'],
 ['Выдача','Сдайте устройство','На выходе 20,0 В. Передайте зарядку Вере.',null,'Открыть заказ'],
 ['Выдача','Ремонт оплачен','Наряд закрыт. В кассу поступило $154.',null,'Повторить ремонт']];
let step=0,selected=null,page=null,folded=false;
function announce(text){$('live').textContent=text}
function pick(i){selected=i;announce('Выбрано: '+tools[i]);render()}
function openPC(tab){page=tab;render();$('exit').focus()}
function closePC(){page=null;render();$('do').focus()}
function next(){step++;selected=null;announce(flow[step][1]);render()}
function act(){let required=flow[step][3];if(step===6){step=0;selected=null;render();return}if(step===2||step===5){openPC(step===2?'shop':'order');return}if(selected!==required){pick(required);return}next()}
function commit(){if(page==='shop'&&step===2||page==='order'&&step===5){next();closePC()}else if(page==='order'&&step===2)openPC('shop');else closePC()}
function render(){let [phase,title,hint,required,action]=flow[step];
$('cash').textContent='$'+(355-(step>=3?4:0)+(step===6?154:0));$('task').hidden=folded;$('fold').setAttribute('aria-expanded',String(!folded));$('foldSign').textContent=folded?'+':'−';$('phase').textContent=phase+'   '+Math.min(step+1,6)+'/6';$('objective').textContent=title;$('hint').textContent=hint;document.querySelector('.progress').innerHTML=Array.from({length:6},(_,i)=>'<i class="'+(i<=step?'on':'')+'"></i>').join('');
$('value').textContent=step>=5?'20,0 В':step>=1?'OL':'···';$('result').textContent=step>=5?'USB-C / норма':step>=1?'F1 / обрыв':'Ожидание замера';$('hand').textContent=selected===null?'Инструмент свободен':'В руках: '+tools[selected];$('do').lastElementChild.textContent=required!==null&&selected!==required?'Взять: '+tools[required]:action;
document.querySelectorAll('[data-tool]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.tool)===selected));
$('pc').hidden=!page;for(const el of document.querySelectorAll('main > :not(#pc):not(#live)'))el.inert=!!page;if(!page)return;const shop=page==='shop';document.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-current',b.dataset.tab===page?'page':'false'));$('kicker').textContent=shop?'Заявка на снабжение / F1':'Квитанция приёмки / № 014';$('subject').textContent=shop?'Предохранитель 5 А':'Зарядное устройство GaN';$('desc').textContent=shop?'Проверенная деталь для входной цепи. После покупки поступит в лоток.':'Вера: «Ноутбук перестал заряжаться. Индикатор тоже погас».';
const rows=shop?[['Обозначение','F1 · SMD'],['Цена с проверкой','$4'],['В лотке',step===3?'1 шт.':'0 шт.']]:[['Клиент','Вера'],['Текущий этап',title],['Оплата','$154']];$('rows').innerHTML=rows.map(([a,b])=>'<div><dt>'+a+'</dt><dd>'+b+'</dd></div>').join('');$('commit').disabled=shop&&step!==2;$('commit').textContent=shop?(step===2?'Купить за $4 и вернуться':'Покупка не требуется'):step===5?'Сдать за $154':step===2?'Заказать деталь':'К верстаку'}
tools.forEach((name,i)=>{let b=document.createElement('button');b.dataset.tool=i;b.innerHTML='<sup>'+(i+1)+'</sup><span class="glyph" aria-hidden="true">'+glyphs[i]+'</span><b>'+name+'</b>';b.onclick=()=>pick(i);$('belt').append(b)});
$('fold').onclick=()=>{folded=!folded;render()};$('power').onclick=$('details').onclick=()=>openPC('order');$('exit').onclick=closePC;$('do').onclick=act;$('commit').onclick=commit;document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{page=b.dataset.tab;render()});document.addEventListener('keydown',e=>{if(e.repeat||e.ctrlKey||e.metaKey||e.altKey)return;if(e.key==='Escape'&&page)closePC();if(page)return;if(e.code==='KeyP')openPC('order');if(e.code==='KeyE')act();if(/^[1-4]$/.test(e.key))pick(+e.key-1)});render();
