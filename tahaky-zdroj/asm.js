const fs=require('fs');
const css=fs.readFileSync('base.css','utf8');
let body=fs.readFileSync('body.html','utf8').replace('{TABLE1}',fs.readFileSync('table1.html','utf8')).split('@@EDGE@@').join(fs.readFileSync('edge.html','utf8').trim());
const js=`<script>window.addEventListener('load',function(){var r=[];document.querySelectorAll('.page').forEach(function(p,i){var c=p.querySelector('.content');var l=c.lastElementChild;var cb=c.getBoundingClientRect();r.push('p'+(i+1)+': '+Math.round((l.getBoundingClientRect().bottom-cb.top)/3.7795)+'/'+Math.round((cb.bottom-cb.top)/3.7795)+'mm'+(l.getBoundingClientRect().bottom>cb.bottom+1?' PRETEKA':''));});var d=document.createElement('div');d.id='fitreport';d.textContent=r.join(' | ');d.style.display='none';document.body.appendChild(d);});</script>`;
const html=`<!DOCTYPE html>\n<html lang="sk"><head><meta charset="UTF-8"><title>Ako čítať ako filozof – Ťahák | FilozofiaDenne</title><style>${css}</style></head><body>${body}${js}</body></html>`;
const root='C:/Users/marko.marciano/OneDrive - Accenture/Desktop/filozofiadenne-web';
fs.writeFileSync(root+'/tahaky-zdroj/tahak-citat-ako-filozof.html',html);
