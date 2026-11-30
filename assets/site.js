// Menu mobile + rotation des événements de l'accueil. Aucune librairie.
(function () {
  var btn = document.querySelector('.menu-toggle');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Bandeaux des pages : le calque photo fixe prend la position et la hauteur du bandeau au chargement
  var heroes = document.querySelectorAll('.page-hero.has-img');
  function sizeHeroes() {
    for (var k = 0; k < heroes.length; k++) {
      var h = heroes[k];
      h.style.setProperty('--ph-top', (h.getBoundingClientRect().top + window.pageYOffset) + 'px');
      h.style.setProperty('--ph-h', h.offsetHeight + 'px');
    }
  }
  if (heroes.length) { sizeHeroes(); window.addEventListener('resize', sizeHeroes); window.addEventListener('load', sizeHeroes); }

  // Événements : un à la fois, en boucle (accueil seulement)
  var stage = document.getElementById('stage');
  if (!stage) return;
  // Retire les événements déjà passés (au cas où le site n'a pas été reconstruit aujourd'hui)
  var d = new Date(), today = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  [].slice.call(stage.querySelectorAll('.slide')).forEach(function (s) {
    if (s.getAttribute('data-end') < today) s.parentNode.removeChild(s);
  });
  var first = stage.querySelector('.slide');
  if (!first) { var sec = document.getElementById('prochains'); if (sec) sec.style.display = 'none'; return; }
  first.classList.add('on');
  var slides = [].slice.call(stage.querySelectorAll('.slide'));
  var dots = document.getElementById('dots');
  var prog = document.getElementById('prog');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var DELAY = 6000, i = 0, timer, paused = false;
  slides.forEach(function (s, n) {
    var b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', 'Événement ' + (n + 1));
    b.addEventListener('click', function () { show(n); });
    dots.appendChild(b);
  });
  function show(n) {
    i = n;
    slides.forEach(function (s, k) { s.classList.toggle('on', k === n); });
    [].forEach.call(dots.children, function (b, k) { b.setAttribute('aria-current', k === n ? 'true' : 'false'); });
    clearTimeout(timer);
    prog.classList.remove('run'); void prog.offsetWidth;
    if (!reduce && !paused && slides.length > 1) {
      prog.classList.add('run');
      timer = setTimeout(function () { show((i + 1) % slides.length); }, DELAY);
    }
  }
  stage.addEventListener('mouseenter', function () { paused = true; clearTimeout(timer); prog.classList.remove('run'); });
  stage.addEventListener('mouseleave', function () { paused = false; show(i); });
  show(0);
})();

/* apparition des sections au défilement */
(function () {
  var els = document.querySelectorAll('.rv');
  if (!els.length) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) return;
  document.documentElement.classList.add('js');
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
  els.forEach(function (el) { io.observe(el); });
})();

/* calendrier des événements */
(function () {
  var box = document.getElementById('cal'), list = document.getElementById('cal-list'), raw = document.getElementById('cal-data');
  if (!box || !raw) return;
  var evs; try { evs = JSON.parse(raw.textContent); } catch (e) { return; }
  var MOIS = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
  var DOW = ['D','L','M','M','J','V','S'], ABR = ['janv','févr','mars','avr','mai','juin','juil','août','sept','oct','nov','déc'];
  var now = new Date(), todayKey = now.getFullYear() + '-' + p2(now.getMonth() + 1) + '-' + p2(now.getDate());
  var y = now.getFullYear(), m = now.getMonth();
  // si le mois courant n'a rien et qu'un événement s'en vient, on ouvre ce mois-là
  if (!evs.some(function (e) { return e.d.slice(0, 7) === y + '-' + p2(m + 1) && e.d >= todayKey; })) {
    var nx = evs.filter(function (e) { return e.d >= todayKey; })[0];
    if (nx) { y = +nx.d.slice(0, 4); m = +nx.d.slice(5, 7) - 1; }
  }
  var minY = +evs[0].d.slice(0, 4), minM = +evs[0].d.slice(5, 7) - 1, last = evs[evs.length - 1];
  var maxY = Math.max(+last.d.slice(0, 4), now.getFullYear()), maxM = +last.d.slice(0, 4) >= now.getFullYear() ? +last.d.slice(5, 7) - 1 : now.getMonth();
  function p2(n) { return (n < 10 ? '0' : '') + n; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function render() {
    var key = y + '-' + p2(m + 1), first = new Date(y, m, 1).getDay(), days = new Date(y, m + 1, 0).getDate();
    var byDay = {};
    evs.forEach(function (e) { if (e.d.slice(0, 7) === key) (byDay[+e.d.slice(8)] = byDay[+e.d.slice(8)] || []).push(e); });
    var h = '<div class="cal-head"><button type="button" class="cal-nav" id="cal-prev" aria-label="Mois précédent">&#8249;</button>'
          + '<h3 class="cal-title" aria-live="polite">' + MOIS[m] + ' ' + y + '</h3>'
          + '<button type="button" class="cal-nav" id="cal-next" aria-label="Mois suivant">&#8250;</button></div><div class="cal-grid" role="grid">';
    DOW.forEach(function (d) { h += '<div class="cal-dow" aria-hidden="true">' + d + '</div>'; });
    for (var i = 0; i < first; i++) h += '<span class="cal-d out"></span>';
    for (var d = 1; d <= days; d++) {
      var k = key + '-' + p2(d), cls = 'cal-d' + (k === todayKey ? ' today' : ''), ds = byDay[d];
      if (ds) {
        cls += ' has' + (k < todayKey ? ' past' : '');
        h += '<a class="' + cls + '" href="#' + esc(ds[0].a) + '" aria-label="' + d + ' ' + MOIS[m] + ' : ' + esc(ds.map(function (e) { return e.t; }).join(', ')) + '">' + d + '</a>';
      } else h += '<span class="' + cls + '">' + d + '</span>';
    }
    box.innerHTML = h + '</div>';
    var all = evs.filter(function (e) { return e.d.slice(0, 7) === key; });
    list.innerHTML = '<h3>' + MOIS[m] + ' ' + y + '</h3>' + (all.length ? '<ul>' + all.map(function (e) {
      return '<li><a href="#' + esc(e.a) + '"><span class="dt">' + (+e.d.slice(8)) + '<small>' + ABR[+e.d.slice(5, 7) - 1] + '</small></span><span class="tt">' + esc(e.t) + (e.h ? '<small>' + esc(e.h) + '</small>' : '') + '</span></a></li>';
    }).join('') + '</ul>' : '<p class="cal-none">Aucun événement ce mois-ci.</p>');
    var pv = document.getElementById('cal-prev'), nt = document.getElementById('cal-next');
    pv.disabled = (y < minY || (y === minY && m <= minM)); nt.disabled = (y > maxY || (y === maxY && m >= maxM));
    pv.style.opacity = pv.disabled ? .35 : 1; nt.style.opacity = nt.disabled ? .35 : 1;
    pv.onclick = function () { if (pv.disabled) return; m--; if (m < 0) { m = 11; y--; } render(); };
    nt.onclick = function () { if (nt.disabled) return; m++; if (m > 11) { m = 0; y++; } render(); };
  }
  render();
})();
