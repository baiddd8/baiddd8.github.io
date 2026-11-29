const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto('http://localhost:8766/sunset-lines/', {waitUntil:'networkidle'});
  const r = await p.evaluate(async () => {
    const net = await (await fetch('network.json?x='+Date.now())).json();
    const names = net.stops.map(s=>s.name).concat(net.gamestops.map(g=>g[0]));
    const inp = document.querySelector('#inA'); const fails=[];
    for (const n of names){
      inp.value = n; inp.dispatchEvent(new Event('input'));
      const first = document.querySelector('#sA button[data-i] span:last-child');
      const t = first ? first.childNodes[0].textContent.trim() : '';
      if (t !== n) fails.push(n+' -> '+t);
    }
    const {plan, STOPS} = window.__SL; const all=new Set(['bus','metro','mover','train']);
    let noRoute=0, total=0, ex=[];
    for (let i=0;i<STOPS.length;i+=3) for (let j=1;j<STOPS.length;j+=5){ if(i===j) continue; total++;
      const l = plan(STOPS[i],STOPS[j],all); if (!l.length) noRoute++;
      // check each ride leg is consecutive stops of its line
      for (const r of l) for (const leg of r.legs) if (leg.kind==='ride'){
        const L = net.lines.find(x=>x.id===leg.line); const ids = leg.stops.map(k=>STOPS[k].id);
        for (let k=1;k<ids.length;k++){ const a=L.stops.indexOf(ids[k-1]), b=L.stops.indexOf(ids[k]);
          if (Math.abs(a-b)!==1 && !(L.loop)) ex.push(L.id+':'+ids[k-1]+'>'+ids[k]); } } }
    return {checked:names.length, fails, total, noRoute, badLegs:[...new Set(ex)].slice(0,10)};
  });
  console.log(JSON.stringify(r,null,1)); console.log('errors',errs); await b.close();
})();
