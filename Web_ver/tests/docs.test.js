// Every link between the documents of the Reference page must lead to an existing place.
import { describe, expect, it } from 'vitest';
import { DOCS, OVERVIEW_BUTTON, docHtml, linkTarget, overviewAnchor, parseRef, refRoute } from '../src/ui/docs.js';

const idsOf = (key) => new Set([...docHtml(key).matchAll(/ id="([^"]+)"/g)].map((m) => m[1]));
const hrefsOf = (key) => [...docHtml(key).matchAll(/<a href="([^"]+)"/g)].map((m) => m[1].replace(/&amp;/g, '&'));

describe('Reference documents', () => {
  it.each(Object.keys(DOCS))('%s: every link has a target', (key) => {
    const missing = [];
    for (const href of hrefsOf(key)) {
      const target = linkTarget(key, href);
      if (!target) continue; // web page or source file
      const route = parseRef(refRoute(target.key, target.anchor)); // what a click ends up with
      if (DOCS[route.key] == null || (route.anchor && !idsOf(route.key).has(route.anchor))) missing.push(href);
    }
    expect(missing).toEqual([]);
  });

  it.each(Object.keys(DOCS))('%s: no id is used twice', (key) => {
    const ids = [...docHtml(key).matchAll(/ id="([^"]+)"/g)].map((m) => m[1]);
    expect(ids.filter((id, i) => ids.indexOf(id) !== i)).toEqual([]);
  });

  it.each([...OVERVIEW_BUTTON])('%s has an overview to go back to', (key) => {
    expect(idsOf(key)).toContain(overviewAnchor(key));
  });

  it('names headings the way GitHub does', () => {
    expect(idsOf('nfc_forum_2_0/NCI_Core')).toContain('core_reset_cmd--20-00');
    expect(idsOf('nxp/HDLL')).toContain('錯誤--狀態-rsp01--31');
  });
});
