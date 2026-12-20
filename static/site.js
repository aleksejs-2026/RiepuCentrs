const menu=document.querySelector('#menu');
const toggle=document.querySelector('#toggle');
toggle.onclick=()=>toggle.setAttribute('aria-expanded',menu.classList.toggle('open'));
menu.onclick=()=>{menu.classList.remove('open');toggle.setAttribute('aria-expanded','false')};
document.querySelector('#back')?.addEventListener('click',()=>history.back());
const units=document.querySelector('#units');
if(units){
 const calc=()=>document.querySelector('#cost').textContent=units.checkValidity()?'Kopā · '+new Intl.NumberFormat('lv-LV',{style:'currency',currency:'EUR'}).format(units.value*units.dataset.price/100):'';
 units.oninput=calc;calc();
}
