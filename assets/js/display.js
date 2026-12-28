const catalog = document.querySelector('#catalog');
function filterProducts() {
  if (!catalog) return;
  const group = location.hash.replace(/^#catalog-/, '') || 'all';
  const cards = [...catalog.querySelectorAll('[data-groups]')];
  const match = card => card.dataset.groups.split(' ').includes(group);
  const active = group !== 'all' && cards.some(match);
  for (const card of cards) card.hidden = active && !match(card);
  const link = [...document.links].find(a => a.hash === location.hash && a.textContent.trim());
  catalog.querySelector('h2').textContent = active ? link?.textContent.trim() || 'All Products' : 'All Products';
  if (location.hash.startsWith('#catalog-')) catalog.scrollIntoView();
}
window.addEventListener('hashchange',filterProducts);
filterProducts();
document.addEventListener('click',e=>{
  const menu = document.querySelector('.phone');
  if (menu && !e.target.closest('summary')) menu.open=false;
  if (e.target.closest('a')?.hash?.startsWith('#catalog-')) setTimeout(filterProducts,0);
});
document.addEventListener('keydown',e=>{if(e.key==='Escape') document.querySelector('.phone')?.removeAttribute('open')});
for(const component of document.querySelectorAll('slider-component')){
  const list=component.querySelector('.slider');
  if(!list) continue;
  const controls=component.querySelector('.slider-buttons');
  if(!controls) continue;
  const step=()=>list.children[1].offsetLeft-list.children[0].offsetLeft;
  const prev=controls.querySelector('[name=previous]'),next=controls.querySelector('[name=next]');
  function update(){
    const max=list.scrollWidth-list.clientWidth;
    controls.style.display=max<2?'none':'flex';
    prev.disabled=list.scrollLeft<2;
    next.disabled=list.scrollLeft>=max-2;
    if(step()>0){
      controls.querySelector('.slider-counter--current').textContent=1+Math.round(list.scrollLeft/step());
      controls.querySelector('.slider-counter--total').textContent=1+Math.ceil(max/step());
    }
  }
  prev.onclick=()=>list.scrollBy({left:-step(),behavior:'smooth'});
  next.onclick=()=>list.scrollBy({left:step(),behavior:'smooth'});
  list.addEventListener('scroll',update);
  new ResizeObserver(update).observe(list);
}
const gallery=document.querySelector('.gallery');
if(gallery){
  const zoom=gallery.querySelector('.zoom'), dialog=document.querySelector('dialog');
  const choices=[...gallery.querySelectorAll('.thumbs button')];
  for(const choice of choices) choice.onclick=()=>{
    choices.forEach(c=>c.setAttribute('aria-pressed',String(c===choice)));
    const img=choice.firstElementChild.cloneNode();img.sizes='(max-width:749px) 94vw, 50vw';
    zoom.replaceChildren(img);
  };
  zoom.onclick=()=>{
    dialog.querySelector('img')?.remove();
    const img=zoom.firstElementChild.cloneNode();img.sizes='95vw';
    dialog.append(img);dialog.showModal();
  };
  dialog.onclick=()=>dialog.close();
}
