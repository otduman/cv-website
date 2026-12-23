// The three films: each loads just before it scrolls into view and plays only while it is on screen.
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
for(const v of document.querySelectorAll('video')){
  let stopped=calm;const name=v.dataset.film,b=document.createElement('button');b.type='button';v.after(b);
  const show=()=>{const s=v.paused?'Play':'Pause';b.ariaLabel=s+' animation';b.innerHTML=`<svg aria-hidden="true"><use href="#${s.toLowerCase()}"/></svg>`};
  // fetch early, just before a film scrolls into view, and in the size it is shown at
  const load=()=>{if(!v.src){v.src='assets/films/'+name+(v.clientWidth*Math.min(devicePixelRatio,2)>900?'':'-s')+'.mp4';v.preload='auto'}};
  const play=()=>{load();v.play().catch(()=>{})};
  v.onplay=v.onpause=show;show();b.onclick=()=>{stopped=!v.paused;stopped?v.pause():play()};
  if(!calm)new IntersectionObserver((e,o)=>{if(e.at(-1).isIntersecting){load();o.disconnect()}},{rootMargin:'600px'}).observe(v);
  new IntersectionObserver(e=>{e.at(-1).isIntersecting?stopped||play():v.pause()},{threshold:.15}).observe(v);
}
