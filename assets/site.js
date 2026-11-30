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
