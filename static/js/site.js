// Marca que hay JavaScript para que el CSS pueda plegar el menú y animar.
(function () {
  var root = document.documentElement;
  root.classList.add('js');
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if ('IntersectionObserver' in window && !calm) root.classList.add('js-reveal');
})();

document.addEventListener('DOMContentLoaded', function () {
  setupMenu();
  setupHeader();
  setupReveal();
  setupLightbox();
});

// ---------- Menú en pantallas chicas ----------
function setupMenu() {
  var button = document.querySelector('.menu-btn');
  var nav = document.getElementById('menu');
  if (!button || !nav) return;

  function close() {
    nav.classList.remove('open');
    button.setAttribute('aria-expanded', 'false');
  }

  button.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    button.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && nav.classList.contains('open')) {
      close();
      button.focus();
    }
  });

  // Al pasar a pantalla grande, el menú vuelve a su estado normal.
  window.addEventListener('resize', function () {
    if (window.innerWidth > 992) close();
  });
}

// ---------- Encabezado con sombra al bajar; botón de WhatsApp flotante ----------
function setupHeader() {
  var root = document.documentElement;
  var ticking = false;
  function update() {
    var y = window.scrollY || window.pageYOffset;
    root.classList.toggle('is-scrolled', y > 8);
    root.classList.toggle('show-fab', y > 480);
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) {
      window.requestAnimationFrame(update);
      ticking = true;
    }
  }, { passive: true });
  update();
}

// ---------- Aparición suave de los bloques al hacer scroll ----------
function setupReveal() {
  if (!document.documentElement.classList.contains('js-reveal')) return;
  var items = document.querySelectorAll('[data-reveal]');

  // Los elementos hermanos entran uno tras otro.
  items.forEach(function (el) {
    var siblings = Array.prototype.filter.call(el.parentElement.children, function (c) {
      return c.hasAttribute('data-reveal');
    });
    var index = siblings.indexOf(el);
    if (index > 0) el.style.transitionDelay = Math.min(index, 6) * 90 + 'ms';
  });

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

  items.forEach(function (el) { observer.observe(el); });
}

// ---------- Visor de fotos de la galería ----------
function setupLightbox() {
  var dialog = document.querySelector('.lightbox');
  var links = Array.prototype.slice.call(document.querySelectorAll('[data-lightbox]'));
  if (!dialog || !links.length || typeof dialog.showModal !== 'function') return;

  var img = dialog.querySelector('img');
  var caption = dialog.querySelector('figcaption');
  var current = 0;

  function show(index) {
    current = (index + links.length) % links.length;
    var link = links[current];
    var text = link.closest('figure').querySelector('figcaption');
    img.src = link.getAttribute('href');
    img.alt = text ? text.textContent.trim() : '';
    caption.textContent = img.alt;
  }

  links.forEach(function (link, index) {
    link.addEventListener('click', function (event) {
      event.preventDefault();
      show(index);
      dialog.showModal();
    });
  });

  dialog.querySelector('.lb-close').addEventListener('click', function () { dialog.close(); });
  dialog.querySelector('.lb-prev').addEventListener('click', function () { show(current - 1); });
  dialog.querySelector('.lb-next').addEventListener('click', function () { show(current + 1); });

  // Clic fuera de la foto cierra.
  dialog.addEventListener('click', function (event) {
    if (event.target === dialog) dialog.close();
  });

  dialog.addEventListener('keydown', function (event) {
    if (event.key === 'ArrowLeft') show(current - 1);
    if (event.key === 'ArrowRight') show(current + 1);
  });

  // Deslizar con el dedo en el celular.
  var startX = null;
  dialog.addEventListener('touchstart', function (e) { startX = e.touches[0].clientX; }, { passive: true });
  dialog.addEventListener('touchend', function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
    startX = null;
  });

  if (links.length < 2) {
    dialog.querySelector('.lb-prev').hidden = true;
    dialog.querySelector('.lb-next').hidden = true;
  }
}
