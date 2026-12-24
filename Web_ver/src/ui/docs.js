// Bundles ../Docs/**/*.md (repo root Docs/) at build time and renders them with marked.
// Doc keys are paths relative to Docs/ without ".md", e.g. "nxp/RF_Management".
import { marked } from 'marked';

const RAW = import.meta.glob('../../../Docs/**/*.md', { query: '?raw', import: 'default', eager: true });

export const DOCS = {};
for (const [path, text] of Object.entries(RAW)) {
  const key = path.replace(/^.*\/Docs\//, '').replace(/\.md$/, '');
  DOCS[key] = text;
}

export const DOC_GROUPS = [
  { dir: '', label: '總覽', files: ['README'] },
  { dir: 'nfc_forum_2_0', label: 'NFC Forum 2.0', files: ['NCI_Core', 'RF_Management', 'NFCEE_Management', 'Tables'] },
  { dir: 'nxp', label: 'NXP', files: ['NCI_Core', 'RF_Management', 'NFCEE_Management', 'Proprietary', 'HDLL', 'Tables'] },
  { dir: 'nfc_forum_2_3', label: 'NFC Forum 2.3 (未接上)', files: ['README'] },
];

/** Documents with a "back to overview" button on the Reference page */
export const OVERVIEW_BUTTON = new Set([
  'nfc_forum_2_0/NCI_Core', 'nfc_forum_2_0/RF_Management', 'nfc_forum_2_0/NFCEE_Management',
  'nxp/NCI_Core', 'nxp/NFCEE_Management', 'nxp/Proprietary', 'nxp/HDLL',
]);

export const docKey = (dir, file) => (dir ? `${dir}/${file}` : file);

/** Heading text -> the anchor GitHub gives it: "CORE_RESET_CMD — 20 00" -> "core_reset_cmd--20-00" */
const slug = (text) => text.trim().toLowerCase().replace(/[^\p{L}\p{M}\p{N}\p{Pc}\- ]/gu, '').replace(/ /g, '-');

/** Give every heading its GitHub anchor as id (marked does not); the overview tables link to these. */
function addHeadingIds(html) {
  const used = new Set([...html.matchAll(/ id="([^"]+)"/g)].map((m) => m[1]));
  const count = new Map();
  return html.replace(/<h([1-6])>(.*?)<\/h\1>/gs, (whole, level, inner) => {
    const base = slug(inner.replace(/<[^>]*>/g, '').replace(/&(?:#\d+|\w+);/g, ''));
    const n = count.get(base) ?? 0;
    count.set(base, n + 1);
    const id = n ? `${base}-${n}` : base;
    if (!id || used.has(id)) return whole;
    used.add(id);
    return `<h${level} id="${id}">${inner}</h${level}>`;
  });
}

const htmlCache = new Map();
export function docHtml(key) {
  if (!htmlCache.has(key)) {
    const text = DOCS[key];
    htmlCache.set(key, text == null ? `<p>找不到文件：${key}</p>` : addHeadingIds(marked.parse(text)));
  }
  return htmlCache.get(key);
}

/** Anchor of the overview heading ("總覽", "Command 總覽"), or undefined */
export const overviewAnchor = (key) => docHtml(key).match(/<h2 id="([^"]*總覽)">/)?.[1];

/** "/a/b/../c" -> "a/c" */
function normPath(p) {
  const out = [];
  for (const part of p.split('/')) {
    if (!part || part === '.') continue;
    if (part === '..') out.pop();
    else out.push(part);
  }
  return out.join('/');
}

export const refRoute = (key, anchor) => `#/ref/${key}${anchor ? `/${encodeURIComponent(anchor)}` : ''}`;

/** Inverse of refRoute. Keys are "README" or "<dir>/<file>"; anything after is the anchor. */
export function parseRef(hash) {
  const parts = hash.replace(/^#\/ref\/?/, '').split('?')[0].split('/').filter(Boolean);
  const n = parts[0] === 'README' ? 1 : 2;
  const rest = parts.slice(n);
  return { key: parts.slice(0, n).join('/'), anchor: rest.length ? decodeURIComponent(rest.join('/')) : null };
}

/** Where a link in document `key` leads: { key, anchor } of a document, or null for anything else. */
export function linkTarget(key, href) {
  if (/^https?:/.test(href)) return null;
  const [path, hash] = href.split('#');
  const anchor = hash && decodeURIComponent(hash); // marked percent-encodes Chinese anchors
  if (!path) return { key, anchor };
  if (!path.endsWith('.md')) return null;
  const dir = key.includes('/') ? key.slice(0, key.lastIndexOf('/')) : '';
  const target = normPath(`${dir}/${path.slice(0, -3)}`);
  return DOCS[target] == null ? null : { key: target, anchor };
}

/**
 * Render a doc into `container` and rewrite its links:
 *   *.md(#anchor) -> app route #/ref/<key>/<anchor>, "#x" -> same doc anchor,
 *   python source links -> inert (not available in the web build), http -> new tab.
 */
export function renderDoc(container, key) {
  container.innerHTML = docHtml(key);
  for (const a of container.querySelectorAll('a[href]')) {
    const href = a.getAttribute('href');
    if (/^https?:/.test(href)) {
      a.target = '_blank';
      a.rel = 'noopener';
      continue;
    }
    const target = linkTarget(key, href);
    if (target) a.setAttribute('href', refRoute(target.key, target.anchor));
    else a.replaceWith(inert(a, /\.md(#|$)/.test(href) ? '此文件不在網頁版中' : '原始碼連結（網頁版不提供）'));
  }
  // Tables wide -> horizontal scroll wrapper
  for (const t of container.querySelectorAll('table')) {
    const wrap = document.createElement('div');
    wrap.className = 'table-wrap';
    t.replaceWith(wrap);
    wrap.append(t);
  }
}

function inert(a, title) {
  const span = document.createElement('span');
  span.className = 'inert-link';
  span.title = title;
  span.append(...a.childNodes);
  return span;
}

/** scroll to an anchor id inside container (ids are lower/upper-case handler/table names) */
export function scrollToAnchor(container, anchor) {
  if (!anchor) {
    container.scrollTop = 0;
    return null;
  }
  const el = container.querySelector(`[id="${CSS.escape(anchor)}"]`)
    || container.querySelector(`[id="${CSS.escape(anchor.toLowerCase())}"]`);
  if (el) {
    el.scrollIntoView({ block: 'start' });
    const heading = !/^H\d$/.test(el.tagName) && el.nextElementSibling && /^H\d$/.test(el.nextElementSibling.tagName) ? el.nextElementSibling : el;
    heading.classList.add('flash');
    setTimeout(() => heading.classList.remove('flash'), 1600);
  }
  return el;
}
