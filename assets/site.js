/* Progressive enhancement: stories, videos and all article links exist in HTML. */
(() => {
  // Old section addresses of the home page now live on the preparation guide.
  const moved = {'#equipment': 'equipment', '#booking': 'booking', '#preparation': 'preparation'};
  if (document.body.dataset.pageType === 'home' && moved[location.hash]) location.replace('/guide/travel-prep#' + moved[location.hash]);
  // Netlify returns here after the enquiry form is sent.
  const thanks = document.getElementById('thank-you-page');
  if (thanks && new URLSearchParams(location.search).get('success') === 'true') {
    [...thanks.parentElement.children].forEach(part => { part.hidden = part !== thanks; });
    thanks.querySelector('h2').focus({preventScroll: true});
  }
  // Same GA4 event as before: which video links are used, on the public site only.
  document.addEventListener('click', event => {
    const link = event.target.closest('a[data-video-id]');
    if (!link || !/^(www\.)?tomotravel-pm\.com$/.test(location.hostname) || typeof window.gtag !== 'function') return;
    window.gtag('event', 'video_link_click', {video_id: link.dataset.videoId, destination: link.dataset.videoPlatform || 'site', source_page: location.pathname});
  });
  const progress = document.querySelector('.reading-progress');
  const prose = document.querySelector('.story-prose');
  if (progress && prose) {
    let queued = false;
    const update = () => {
      queued = false;
      const box = prose.getBoundingClientRect();
      const span = Math.max(1, box.height - window.innerHeight * 0.6);
      const value = Math.min(1, Math.max(0, -box.top / span));
      progress.style.setProperty('--progress', value.toFixed(4));
    };
    const request = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
    window.addEventListener('scroll', request, {passive: true});
    window.addEventListener('resize', request);
    update();
  }
  document.querySelectorAll('[data-play-video]').forEach(button => {
    const player = button.parentElement.querySelector('iframe');
    if (!player) return;
    button.hidden = false;
    player.tabIndex = -1;
    player.setAttribute('aria-hidden', 'true');
    button.addEventListener('click', () => {
      const url = new URL(player.src);
      url.searchParams.set('autoplay', '1');
      player.src = url.href;
      button.hidden = true;
      player.removeAttribute('aria-hidden');
      player.removeAttribute('tabindex');
      player.focus();
    });
  });
  document.querySelectorAll('[data-copy-link]').forEach(button => {
    button.addEventListener('click', async () => {
      const status = button.parentElement.querySelector('[data-copy-status]');
      button.disabled = true;
      try {
        await navigator.clipboard.writeText(document.querySelector('link[rel="canonical"]')?.href || location.href);
        status.textContent = '記事リンクをコピーしました。';
      } catch {
        status.textContent = 'コピーできませんでした。アドレス欄のURLをコピーしてください。';
      } finally { button.disabled = false; }
    });
  });
  const chapterLinks = [...document.querySelectorAll('.desktop-contents a')];
  if (chapterLinks.length && 'IntersectionObserver' in window) {
    const targets = chapterLinks.map(link => document.getElementById(decodeURIComponent(link.hash.slice(1)))).filter(Boolean);
    const observer = new IntersectionObserver(entries => {
      const active = entries.filter(entry => entry.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
      if (!active) return;
      const parentSection = active.target.closest('.story-section');
      chapterLinks.forEach(link => {
        const id = decodeURIComponent(link.hash.slice(1));
        if (id === active.target.id || (parentSection && id === parentSection.id && !link.closest('ol ol'))) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }, {rootMargin: '-8% 0px -65% 0px'});
    targets.forEach(target => observer.observe(target));
  }
  const search = document.querySelector('.archive-search');
  if (!search) return;
  const query = document.getElementById('travel-query');
  const country = document.getElementById('travel-country');
  const cards = [...document.querySelectorAll('.archive-section .post-card')];
  const topicButtons = [...document.querySelectorAll('[data-filter-topic]')];
  const status = document.querySelector('.archive-status');
  const more = document.querySelector('.archive-more');
  const moreButton = document.querySelector('[data-show-more]');
  const empty = document.querySelector('.archive-empty');
  const normalize = value => value.normalize('NFKC').toLocaleLowerCase('ja').replace(/\s+/g, ' ').trim();
  const initialQuery = new URLSearchParams(location.search).get('q')?.trim();
  if (initialQuery && initialQuery !== '{search_term_string}') query.value = initialQuery;
  const records = cards.map(element => ({element, text: normalize(element.textContent), country: element.dataset.country, topics: element.dataset.topics.split(' ')}));
  let topic = 'all', limit = 12;
  function render() {
    const words = normalize(query.value).split(' ').filter(Boolean);
    const matches = records.filter(row => (country.value === 'all' || country.value === row.country) && (topic === 'all' || row.topics.includes(topic)) && words.every(word => row.text.includes(word) || normalize(row.element.textContent).includes(word)));
    const visible = new Set(matches.slice(0, limit).map(row => row.element));
    cards.forEach(card => { card.hidden = !visible.has(card); });
    topicButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filterTopic === topic)));
    status.textContent = `${matches.length}件の記事 · ${Math.min(limit, matches.length)}件を表示`;
    empty.hidden = matches.length !== 0;
    more.hidden = matches.length <= limit;
    moreButton.textContent = `続きを表示（残り${Math.max(0, matches.length - limit)}件）↓`;
    return matches;
  }
  function resetLimit() { limit = 12; render(); }
  query.addEventListener('input', resetLimit);
  country.addEventListener('change', resetLimit);
  search.addEventListener('submit', event => { event.preventDefault(); resetLimit(); });
  search.addEventListener('reset', () => { topic = 'all'; limit = 12; setTimeout(render, 0); });
  topicButtons.forEach(button => button.addEventListener('click', () => { topic = button.dataset.filterTopic; limit = 12; render(); }));
  document.querySelectorAll('[data-filter-country]').forEach(button => button.addEventListener('click', () => {
    topic = 'all'; query.value = ''; country.value = button.dataset.filterCountry; limit = 12; render();
    document.getElementById('articles')?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  }));
  moreButton.addEventListener('click', () => {
    const matches = render();
    const next = matches[limit];
    limit += 12; render();
    next?.element.querySelector('h2 a, h3 a')?.focus({preventScroll: true});
  });
  render();
})();
