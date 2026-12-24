'use strict'
const $=s=>document.querySelector(s)
const main=$('#main'), dialog=$('#detail')
const {objects,palette}=library
const icons={
  arrow:'M5 19 19 5M6 5h13v13',down:'M12 3v13m-5-5 5 5 5-5M4 16v4h16v-4',
  close:'M5 5l14 14M5 19 19 5',prev:'M20 12H4m7-7-7 7 7 7',next:'M4 12h16m-7-7 7 7-7 7',
  pause:'M8 5v14M16 5v14',play:'M6 4v16l13-8Z',copy:'M9 9h11v12H9zM4 15V4h11',
  zoom:'M16 16l6 6M10 6v8M6 10h8M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0'
}
const icon=n=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[n]+'"/></svg>'
const file=(href,title,primary=false)=>'<a class="action '+(primary?'primary':'')+'" href="assets/'+href+'" download>'+title+icon('down')+'</a>'
const page=(name,body)=>{main.innerHTML='<section class="page"><h1>'+name+'</h1>'+body+'</section>'}
const reduce=matchMedia('(prefers-reduced-motion: reduce)')
let moving=!reduce.matches, toastTimer
function message(str){
  $('#toast').textContent=str
  clearTimeout(toastTimer)
  toastTimer=setTimeout(()=>$('#toast').textContent='',2200)
}
function motionState(){
  const b=$('#motion-toggle')
  if(!b)return
  $('.home').classList.toggle('moving',moving)
  b.innerHTML=icon(moving?'pause':'play')+(moving?'Pause motion':'Play motion')
}
reduce.onchange=()=>{moving=!reduce.matches;motionState()}
function collection(){
  main.innerHTML=`<section class="home"><h1>Living Objects</h1>
    <div class="shelf">${objects.map((o,i)=>`<button class="object" data-id="${o.slug}" aria-haspopup="dialog">
    <span class="float"><img src="assets/objects/${o.slug}/${o.views[0][1]}.webp" alt="" draggable="false"></span>
    <span class="label">${o.name}<span class="arrow">${icon('arrow')}</span></span></button>`).join('')}</div>
    <div class="bottom row"><div class="edition">Collection 01 <i></i> December 2026</div><button class="control" id="motion-toggle"></button></div></section>`
  document.querySelectorAll('.object').forEach((b,i)=>b.onclick=()=>openObject(i))
  $('#motion-toggle').onclick=()=>{moving=!moving;motionState()}
  motionState()
}
let active=0,bg=2,preload=[]
function openObject(n){
  active=(n+objects.length)%objects.length
  const o=objects[active],root='objects/'+o.slug+'/'
  dialog.innerHTML=`<div class="detailgrid"><div class="preview">
  <div class="row"><div class="view">${o.views.map(([title])=>`<button>${title}</button>`).join('')}</div></div>
  <div id="plate"><img alt="${o.alt}" draggable="false"></div>
  <div class="row"><div class="backgrounds">${palette.slice(0,5).map(c=>`<button title="${c.name}" aria-label="${c.name} background" style="background:${c.hex}"></button>`).join('')}</div><div id="inspect"></div></div>
  </div><div class="copy">
   <div class="row"><div class="prevnext"><button aria-label="Previous object">${icon('prev')}</button><button aria-label="Next object">${icon('next')}</button></div><button class="close" autofocus aria-label="Close">${icon('close')}</button></div>
   <div><small>${o.id} &nbsp; / &nbsp; ${o.family}</small><h2 id="objectName">${o.name}</h2></div>
   <p>${o.story}</p>
   <dl><div><dt>Material</dt><dd>${o.material}</dd></div><div><dt>In the archive</dt><dd>${o.appearance}</dd></div><div><dt>${o.status} · ${o.date}</dt><dd id="format"></dd></div></dl>
   <div class="actions"></div>
   </div></div>`
  const plate=$('#plate'),img=$('#plate img'),preview=$('.preview')
  function ground(i){
    bg=i
    preview.style.background=palette[i].hex
    preview.style.color=[1,3].includes(i)?'white':'var(--ink)'
    dialog.querySelectorAll('.backgrounds button').forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
  }
  dialog.querySelectorAll('.backgrounds button').forEach((b,i)=>b.onclick=()=>ground(i))
  ground(bg)
  function select(i){
    const stem=o.views[i][1]
    dialog.querySelectorAll('.view button').forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
    plate.className=''
    img.dataset.view=stem
    img.style.translate=''
    plate.onpointermove=plate.onpointerdown=null
    if(stem==='turn'){
      plate.className='turn'
      $('#format').textContent='Blender study · 32 views · GLB mesh'
      $('.actions').innerHTML=file(root+'computer.glb','3D model',true)+file(root+'model.py','Source')
      $('#inspect').innerHTML='<label class="control">Turn <input type="range" aria-label="Turn the computer" min="0" max="'+(o.frames-1)+'" value="0"></label>'
      const slider=$('#inspect input')
      const url=n=>'assets/'+root+'turn/'+String(n).padStart(2,'0')+'.webp'
      if(!preload.length)preload=Array.from({length:o.frames},(_,i)=>{const im=new Image();im.src=url(i);return im})
      const turn=n=>{slider.value=n;img.src=url(n)}
      turn(0)
      slider.oninput=()=>turn(+slider.value)
      let start,base
      plate.onpointerdown=e=>{plate.setPointerCapture(e.pointerId);start=e.clientX;base=+slider.value}
      plate.onpointermove=e=>{
        if(plate.hasPointerCapture(e.pointerId)){
          const index=base+Math.round((start-e.clientX)/plate.clientWidth*o.frames)
          turn((index%o.frames+o.frames)%o.frames)
        }
      }
    }else{
      img.src='assets/'+root+stem+'.webp'
      $('#format').textContent=o.dimensions[stem].join(' × ')+' px · Transparent'
      $('.actions').innerHTML=file(root+stem+'.png','PNG',true)+file(root+stem+'.webp','WebP')
      $('#inspect').innerHTML='<button class="control">'+icon('zoom')+'Zoom in</button>'
      const magnify=$('#inspect button')
      magnify.onclick=()=>{
        const zoom=plate.classList.toggle('inspect')
        magnify.innerHTML=zoom?'Zoom out':icon('zoom')+'Zoom in'
        img.style.translate=''
      }
      plate.onpointermove=e=>{
        if(!plate.classList.contains('inspect'))return
        const box=plate.getBoundingClientRect()
        img.style.translate=(.5-(e.clientX-box.x)/box.width)*53+'% '+(.5-(e.clientY-box.y)/box.height)*53+'%'
      }
    }
  }
  dialog.querySelectorAll('.view button').forEach((b,i)=>b.onclick=()=>select(i))
  select(0)
  $('.close').onclick=()=>dialog.close()
  $('.prevnext button').onclick=()=>openObject(active-1)
  $('.prevnext button:last-child').onclick=()=>openObject(active+1)
  if(!dialog.open)dialog.showModal()
  dialog.scrollTop=0
  $('.close').focus({preventScroll:true})
}
dialog.onclick=e=>{if(e.target===dialog)dialog.close()}
dialog.onkeydown=e=>{
  if(e.target.matches('input'))return
  if(e.key==='ArrowRight')openObject(active+1)
  if(e.key==='ArrowLeft')openObject(active-1)
}

function type(){
  const faces=['Serif Regular','Sans Regular','Sans Medium','Sans Semibold']
  page('Type',`<div class="settings"><select aria-label="Typeface" id="face">${faces.map(f=>'<option>Otherworld '+f+'</option>').join('')}</select>
    <label>Size <input id="size" min="14" max="190" value="${innerWidth<650?44:86}" type="range"><output id="px"></output></label>
    <label><input type="checkbox" id="style"><span id="option"></span></label>
    <button class="textlink" id="reset">Reset</button></div>
    <textarea id="tester" spellcheck="false" aria-label="Sample text"></textarea>
    <div class="row"><div id="version"></div><div class="actions"></div></div>
    <div id="specimen">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz<br>Il1 0O 0123456789 &amp; ?! ₹ € £ $</div>`)
  const face=$('#face'),tester=$('#tester'),size=$('#size'),option=$('#style')
  const initial='A little curiosity goes a long way.'
  tester.value=initial
  function update(){
    const i=face.selectedIndex
    const [family,style]=faces[i].split(' ')
    const base='typography/'+family.toLowerCase()+'/fonts/Otherworld'+family+'-'+style+'.'
    for(const el of [tester,$('#specimen')]){
      el.style.fontFamily='Otherworld '+family
      el.style.fontWeight=[400,400,500,600][i]
      el.style.fontFeatureSettings=option.checked?(i?'"ss01"':'"dlig"'):'normal'
    }
    $('#option').textContent=i?'Single-storey a':'Join ft and tt'
    tester.style.fontSize=size.value+'px'
    $('#px').textContent=size.value+' px'
    $('#version').textContent=i?'0.101 · 401 glyphs':'0.200 · 407 glyphs'
    $('.actions').innerHTML=['otf','ttf','woff2'].map(s=>file(base+s,s.toUpperCase())).join('')
  }
  face.onchange=()=>{option.checked=false;update()}
  size.oninput=option.onchange=update
  $('#reset').onclick=()=>type()
  update()
}
function colour(){
  page('Colour',`<div class="swatches">${palette.map(c=>`<button aria-label="Copy ${c.name} ${c.hex}"><span class="tile" style="background:${c.hex};color:${['Ink','Cobalt'].includes(c.name)?'white':'var(--ink)'}">${icon('copy')}</span><span class="row">${c.name}<code>${c.hex}</code></span><small>${c.use}</small></button>`).join('')}</div><div class="links">${file('tokens/palette.json','JSON')}${file('tokens/palette.css','CSS')}</div>`)
  document.querySelectorAll('.swatches button').forEach((b,i)=>b.onclick=async()=>{
    const value=palette[i].hex
    try{await navigator.clipboard.writeText(value);message(value+' copied')}
    catch{window.prompt('Copy colour',value)}
  })
}
function guide(){
  const notes=[
    ['Principles','Start with space. One strong colour at a time. Keep one thing in sight, and let people miss the joke.','PRINCIPLES.md'],
    ['The mark','Three swallows, in black or reversed white. Keep them together.','identity/README.md'],
    ['Typography','Give a name a moment alone in Serif. Then explain it in Sans.','typography/README.md'],
    ['Objects','The light comes from high on the left. Shadows stay out of the picture.','objects/README.md']
  ]
  page('Field guide',`<div class="feature"><div>${notes.map(([n,p,url],i)=>`<details ${i===0?'open':''}><summary>${n}</summary><p>${p}</p>${file(url,'Read offline')}</details>`).join('')}</div><figure><img class="guide-art" src="assets/identity/flock-lockup.svg" alt="The Flock beside the name Otherworld"><div class="actions note">${file('identity/flock.svg','Flock SVG')}${file('identity/flock-small.svg','Small mark')}${file('identity/flock-lockup.svg','Lockup')}${file('typography/serif/Otherworld.svg','Wordmark')}</div></figure></div>`)
}
function navigate(){
  const views={objects:collection,type,colour,guide}
  const id=Object.hasOwn(views,location.hash.slice(1))?location.hash.slice(1):'objects'
  if(dialog.open)dialog.close()
  document.querySelectorAll('nav a').forEach(a=>{
    if(a.hash==='#'+id)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  })
  views[id]()
  document.title=$('h1').textContent+' · Otherworld Design'
  window.scrollTo(0,0)
}
window.addEventListener('hashchange',navigate)
navigate()
