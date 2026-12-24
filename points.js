(function(){
var PTS={0:50,1:100,2:150,3:200,4:250,5:250,6:300,7:300};
function solved(){try{return JSON.parse(localStorage.getItem('isako_solved')||'[]')}catch(e){return[]}}
function points(){return solved().reduce(function(a,i){return a+(PTS[i]||0)},0)}
function upd(){var e=document.getElementById('ptsTop');if(e)e.textContent=points()}
function json(o){return new Response(JSON.stringify(o),{headers:{'Content-Type':'application/json'}})}
var oldFetch=window.fetch.bind(window);
window.fetch=async function(url,opts){
var u=String(url);
if(u.includes('/api/points'))return json({solved:solved(),points:points()});
if(u.includes('/api/token'))return json({token:'local'});
if(u.includes('/api/solve')){try{var b=JSON.parse(opts.body);var s=solved();if(!s.includes(b.lab)){s.push(b.lab);localStorage.setItem('isako_solved',JSON.stringify(s))}}catch(e){}upd();return json({ok:true,solved:solved(),points:points()})}
if(u.includes('/api/reset')){localStorage.removeItem('isako_solved');upd();return json({ok:true})}
return oldFetch(url,opts);
};
})();
