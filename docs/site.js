const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const mobile = matchMedia('(max-width: 700px)');
const nav = $('.main-nav');
const menu = $('.menu-toggle');

document.documentElement.classList.remove('no-js');
function setMenu(open) {
  nav.hidden = mobile.matches && !open;
  menu.setAttribute('aria-expanded', String(mobile.matches && open));
}
setMenu(false);
mobile.addEventListener('change', () => setMenu(false));
menu.addEventListener('click', () => {
  setMenu(menu.getAttribute('aria-expanded') === 'false');
  refreshCTA();
});
nav.addEventListener('click', event => { if (event.target.closest('a')) {
  setMenu(false);
  refreshCTA();
} });
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
    refreshCTA();
  }
});

const cards = $$('.work');
const filters = $$('.filters button');
function filterPortfolio(category, announce = false) {
  filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
  const visible = cards.filter(card => {
    card.hidden = category !== 'tutti' && card.dataset.category !== category;
    return !card.hidden;
  });
  if (announce && !reducedMotion.matches) {
    visible.forEach(card => {
      card.classList.remove('reveal');
      card.getBoundingClientRect();
      card.classList.add('reveal');
    });
  }
  $('#empty').hidden = visible.length > 0;
  $('#filter-status').textContent = visible.length === 1 ? '1 lavoro' : visible.length + ' lavori';
}
const storage = {
  read() {
    try { return JSON.parse(sessionStorage.getItem('max-portfolio') || '{}'); } catch { return {}; }
  },
  write(data) {
    try { sessionStorage.setItem('max-portfolio', JSON.stringify(data)); } catch {}
  }
};
if (filters.length) {
  $('.filters').hidden = false;
  const saved = storage.read();
  const requested = new URLSearchParams(location.search).get('stile') || saved.filter;
  const valid = filters.some(button => button.dataset.filter === requested);
  filterPortfolio(valid ? requested : 'tutti');
  filters.forEach(button => button.addEventListener('click', () => {
    filterPortfolio(button.dataset.filter, true);
    storage.write({ filter: button.dataset.filter });
  }));
}
function remember(card) {
  const filter = $('.filters [aria-pressed="true"]');
  storage.write({ filter: filter?.dataset.filter || 'tutti', card: card.dataset.work, y: scrollY });
}
cards.forEach(card => $('a', card).addEventListener('click', () => remember(card)));
function restorePortfolio() {
  const saved = storage.read();
  const card = cards.find(item => item.dataset.work === saved.card && !item.hidden);
  if (!card || !Number.isFinite(saved.y)) return false;
  window.scrollTo({ top: saved.y, behavior: 'instant' });
  $('a', card).focus({preventScroll:true});
  return true;
}

const photo = $('.photo-dialog');
const photoImage = $('img', photo);
const zoom = $('[data-zoom]', photo);
let currentPhoto = 0;
let photoItems = [];
let returnFocus;
let swipeStart;
function showPhoto() {
  const item = photoItems[currentPhoto];
  photoImage.src = item.href;
  photoImage.alt = item.dataset.alt;
  $('.photo-label', photo).textContent = item.dataset.alt;
  photo.classList.remove('zoom');
  zoom.setAttribute('aria-pressed', 'false');
  zoom.textContent = 'Ingrandisci';
  $$('[data-step]', photo).forEach(button => button.hidden = photoItems.length < 2);
}
function movePhoto(step) {
  currentPhoto = (currentPhoto + step + photoItems.length) % photoItems.length;
  showPhoto();
}
$$('[data-photo]').forEach(item => item.addEventListener('click', event => {
  if (typeof photo.showModal !== 'function' || event.ctrlKey || event.metaKey) return;
  event.preventDefault();
  returnFocus = item;
  photoItems = $$('[data-photo]', item.closest('.project-images'));
  currentPhoto = photoItems.indexOf(item);
  showPhoto();
  photo.showModal();
  refreshCTA();
}));
$$('[data-step]', photo).forEach(button => button.addEventListener('click', () => movePhoto(Number(button.dataset.step))));
zoom.addEventListener('click', () => {
  const enlarged = photo.classList.toggle('zoom');
  zoom.setAttribute('aria-pressed', String(enlarged));
  zoom.textContent = enlarged ? 'Riduci' : 'Ingrandisci';
});
photo.addEventListener('keydown', event => {
  if (photoItems.length < 2) return;
  if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
    event.preventDefault();
    movePhoto(event.key === 'ArrowRight' ? 1 : -1);
  }
});
photoImage.addEventListener('touchstart', event => {
  swipeStart = event.touches.length === 1 ? event.touches[0].clientX : undefined;
}, {passive:true});
photoImage.addEventListener('touchend', event => {
  if (swipeStart === undefined || photoItems.length < 2 || photo.classList.contains('zoom')) return;
  const distance = event.changedTouches[0].clientX - swipeStart;
  if (Math.abs(distance) > 55) movePhoto(distance < 0 ? 1 : -1);
  swipeStart = undefined;
}, {passive:true});
photo.addEventListener('click', event => { if (event.target === photo) photo.close(); });
photo.addEventListener('close', () => {
  returnFocus?.focus({preventScroll:true});
  refreshCTA();
});

$$('.request-form').forEach(form => {
  const draft = $('.message-draft', form);
  const channel = $('.whatsapp-link', form);
  const result = $('.form-result', form);
  const panel = $('.draft-panel', form);
  function updateLink() {
    channel.href = 'https://wa.me/' + form.dataset.number + '?text=' + encodeURIComponent(draft.value);
  }
  draft.addEventListener('input', updateLink);
  $('[data-edit]', form).addEventListener('click', () => {
    panel.hidden = true;
    result.hidden = true;
    form.elements.idea.focus();
  });
  [...form.elements].filter(field => ['idea','zone','size'].includes(field.name)).forEach(field => {
    field.addEventListener('input', () => {
      panel.hidden = true;
      result.hidden = true;
    });
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const idea = form.elements.idea.value.trim();
    if (!idea) {
      result.hidden = false;
      result.textContent = 'Descrivi brevemente la tua idea.';
      form.elements.idea.focus();
      return;
    }
    const zone = form.elements.zone.value.trim();
    const size = form.elements.size.value.trim();
    const reference = form.dataset.reference;
    draft.value = ['Ciao Max, vorrei chiederti un appuntamento.', '', 'Idea: ' + idea,
      zone && 'Zona: ' + zone, size && 'Dimensione: ' + size,
      reference && 'Riferimento dal portfolio: ' + reference].filter(Boolean).join('\n');
    updateLink();
    result.hidden = false;
    result.textContent = 'Puoi modificare la bozza prima di aprire WhatsApp.';
    panel.hidden = false;
    draft.focus();
  });
  $('[data-copy]', form).addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(draft.value);
      result.textContent = 'Testo copiato.';
    } catch {
      draft.focus();
      draft.select();
      result.textContent = 'Selezione pronta. Usa il comando Copia del dispositivo.';
    }
  });
  $('[data-prepare]', form).hidden = false;
});

const single = document.body.dataset.single === 'true';
const projectViews = $$('[data-project-view]');
const homepage = $('[data-home]');
let activeView;
function getView() {
  const id = location.hash.slice(1).split('/')[0];
  return projectViews.find(view => view.id === id);
}
function applyRoute(initial = false) {
  if (!single) return;
  const selected = getView();
  if (selected === activeView && !initial) return;
  activeView = selected;
  homepage.hidden = Boolean(selected);
  projectViews.forEach(view => view.hidden = view !== selected);
  const pageTitle = selected ? selected.dataset.title + ' · The Max Tattoo' : document.body.dataset.title;
  document.title = pageTitle;
  const main = selected || homepage;
  if (selected && location.hash.endsWith('/richiesta')) {
    requestAnimationFrame(() => $('[data-request]', main).scrollIntoView());
  } else if (selected) {
    scrollTo({top:0,behavior:'instant'});
    $('h1', selected).focus({preventScroll:true});
  } else if (location.hash === '#portfolio') {
    requestAnimationFrame(() => { if (!restorePortfolio()) $('#portfolio').scrollIntoView(); });
  } else if (!initial && !location.hash) {
    scrollTo({top:0,behavior:'instant'});
  }
  refreshCTA();
}
document.addEventListener('click', event => {
  const action = event.target.closest('[data-request-target]');
  if (!action || !single || !activeView) return;
  event.preventDefault();
  const request = $('[data-request]', activeView);
  history.replaceState(null, '', '#' + activeView.id + '/richiesta');
  request.scrollIntoView({behavior:reducedMotion.matches ? 'instant' : 'smooth'});
});

const bar = $('.mobile-cta');
const viewport = window.visualViewport;
function refreshCTA() {
  const context = (single && activeView) || $('main');
  const target = $('[data-request]', context);
  const topAction = $('.hero .actions, .project-copy .button', context);
  const keyboard = viewport && viewport.height < innerHeight - 130;
  const editing = document.activeElement.matches('input,textarea');
  const navHeight = $('.header').getBoundingClientRect().bottom;
  const show = mobile.matches && target && topAction && !keyboard && !editing && !photo.open &&
    menu.getAttribute('aria-expanded') === 'false' &&
    topAction.getBoundingClientRect().bottom <= navHeight &&
    target.getBoundingClientRect().top >= innerHeight - 10;
  if (bar.hidden === Boolean(show)) bar.hidden = !show;
}
window.addEventListener('scroll', refreshCTA, {passive:true});
window.addEventListener('resize', refreshCTA);
window.addEventListener('pageshow', refreshCTA);
viewport?.addEventListener('resize', refreshCTA);
document.addEventListener('focusin', refreshCTA);
document.addEventListener('focusout', () => setTimeout(refreshCTA, 0));
refreshCTA();

if (single) {
  window.addEventListener('hashchange', () => applyRoute());
  applyRoute(true);
} else if (cards.length && location.hash === '#portfolio') {
  const restore = () => requestAnimationFrame(restorePortfolio);
  if (document.readyState === 'complete') restore();
  else window.addEventListener('load', restore, {once:true});
}

if ('IntersectionObserver' in window && !reducedMotion.matches) {
  const observer = new IntersectionObserver(entries => entries.forEach(entry => {
    if (!entry.isIntersecting) return;
    entry.target.classList.add('reveal');
    observer.unobserve(entry.target);
  }), {threshold:.28});
  $$('.cover-story figure').forEach(figure => observer.observe(figure));
}

if (filters.length) {
  $$('[data-style-link]').forEach(link => link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const category = link.dataset.styleLink;
    filterPortfolio(category, true);
    storage.write({filter:category});
    if (single) {
      location.hash = 'portfolio';
    } else {
      history.pushState({portfolioStyle:true}, '', link.getAttribute('href'));
    }
    $('#portfolio-title').setAttribute('tabindex', '-1');
    $('#portfolio-title').focus({preventScroll:true});
    $('#portfolio').scrollIntoView();
  }));
  window.addEventListener('popstate', () => {
    if (single) return;
    const category = new URLSearchParams(location.search).get('stile');
    filterPortfolio(filters.some(button => button.dataset.filter === category) ? category : 'tutti');
  });
}
const coverControls = $('.cover-controls');
if (coverControls) {
  const coverStory = $('.cover-story');
  coverControls.hidden = false;
  $$('[data-cover]', coverControls).forEach(button => button.addEventListener('click', () => {
    const mode = button.dataset.cover;
    coverStory.dataset.mode = mode;
    $$('[data-cover]', coverControls).forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    $$('figure', coverStory).forEach((figure, index) => {
      figure.hidden = mode !== 'entrambi' && mode !== (index === 0 ? 'prima' : 'dopo');
    });
  }));
}
