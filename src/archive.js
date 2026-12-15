'use strict';
// Optional enhancements. The transcript, citations and navigation are all HTML.
const copyButton = document.querySelector('[data-copy-link]');
if (copyButton && navigator.clipboard && window.isSecureContext) {
  copyButton.hidden = false;
  copyButton.addEventListener('click', async () => {
    const status = document.querySelector('[data-copy-status]');
    try {
      await navigator.clipboard.writeText(document.querySelector('link[rel="canonical"]').href);
      status.textContent = 'Link copied';
    } catch {
      status.textContent = 'You can copy the address from your browser.';
    }
  });
}
const readingKey = document.body.dataset.readingKey;
if (readingKey) {
  try {
    const seen = new Set(JSON.parse(localStorage.getItem('tn-seen') || '[]'));
    seen.add(readingKey);
    localStorage.setItem('tn-seen', JSON.stringify([...seen].slice(-500)));
  } catch {
    /* Reading works with storage disabled. */
  }
}
// Linked terms open a definition card. Without JavaScript (or the Popover API),
// the link jumps to the page's "Terms in this exchange" list instead.
const termCard = document.createElement('div');
if (document.querySelector('a.term') && 'showPopover' in termCard) {
  termCard.className = 'term-card';
  termCard.popover = 'auto';
  termCard.setAttribute('role', 'dialog');
  termCard.tabIndex = -1;
  document.body.append(termCard);
  let trigger = null;
  const place = () => {
    const box = trigger.getBoundingClientRect(),
      width = Math.min(340, document.documentElement.clientWidth - 24),
      left = Math.max(12, Math.min(box.left, document.documentElement.clientWidth - width - 12));
    termCard.style.width = width + 'px';
    termCard.style.left = left + scrollX + 'px';
    const below = box.bottom + 8,
      fitsBelow = below + termCard.offsetHeight < innerHeight;
    termCard.style.top =
      (fitsBelow ? below : Math.max(8, box.top - termCard.offsetHeight - 8)) + scrollY + 'px';
  };
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a.term');
    const entry = link && document.getElementById('term-' + link.dataset.term);
    if (!entry) return;
    event.preventDefault();
    trigger = link;
    const more = document.createElement('a');
    more.href = '/glossary/#term-' + link.dataset.term;
    more.textContent = 'Full glossary entry →';
    const heading = document.createElement('p');
    heading.className = 'term-card-heading';
    heading.append(...[...entry.childNodes].map((node) => node.cloneNode(true)));
    const definition = document.createElement('p');
    definition.append(
      ...[...entry.nextElementSibling.childNodes].map((node) => node.cloneNode(true)),
    );
    termCard.replaceChildren(heading, definition, more);
    termCard.setAttribute('aria-label', 'Definition: ' + link.textContent);
    termCard.showPopover();
    place();
    link.setAttribute('aria-expanded', 'true');
    termCard.focus({ preventScroll: true });
  });
  termCard.addEventListener('toggle', (event) => {
    if (event.newState !== 'closed' || !trigger) return;
    trigger.setAttribute('aria-expanded', 'false');
    if (termCard.contains(document.activeElement) || document.activeElement === document.body) {
      trigger.focus({ preventScroll: true });
    }
  });
}
// Same production-only analytics as the existing reader; never record a query or fragment.
recordReaderView(location.pathname, document.title);
