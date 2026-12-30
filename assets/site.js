{
  const q = document.getElementById('q'), chips = [...document.querySelectorAll('[data-f]')], years = [...document.querySelectorAll('.year')];
  const beads = [...document.querySelectorAll('.bead')].sort((a, b) => a.dataset.i - b.dataset.i), more = document.getElementById('more'), none = document.getElementById('none'), say = document.getElementById('say');
  const FIRST = 8, idle = say.textContent;
  let topic = '', open = false;
  const run = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean), short = !open && !topic && !words.length;
    let hits = 0;
    for (const y of years) {
      let n = 0;
      for (const li of y.querySelectorAll('li')) {
        const text = li.textContent.toLowerCase(), ok = (!topic || li.dataset.t === topic) && words.every(w => text.includes(w));
        beads[+li.dataset.i].classList.toggle('off', !ok);
        if (ok) hits++;
        li.hidden = !ok || (short && hits > FIRST);
        if (!li.hidden) n++;
      }
      y.hidden = !n;
    }
    none.hidden = hits > 0; more.hidden = !short;
  };
  for (const c of chips) c.onclick = () => { topic = c.dataset.f; chips.forEach(x => x.setAttribute('aria-pressed', x === c)); run(); };
  q.oninput = run; more.onclick = () => { open = true; run(); };
  for (const b of beads) {
    b.onpointerenter = b.onfocus = () => { say.textContent = b.getAttribute('aria-label'); };
    b.onpointerleave = b.onblur = () => { say.textContent = idle; };
  }
  run();
}
