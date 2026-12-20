const menu=document.querySelector('#menu');
const toggle=document.querySelector('#toggle');
toggle.onclick=()=>toggle.setAttribute('aria-expanded',menu.classList.toggle('open'));
menu.onclick=()=>{menu.classList.remove('open');toggle.setAttribute('aria-expanded','false')};
document.querySelector('#back')?.addEventListener('click',()=>history.back());
