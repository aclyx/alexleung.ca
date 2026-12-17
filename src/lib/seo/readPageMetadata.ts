// Read the same fields from the static export and from the initial document.
// Global schemas (Person, WebSite and navigation) live outside main.
export const pageMetaSelector = [
  'meta[name="description"]',
  'meta[name="robots"]',
  'meta[name^="twitter:"]',
  'meta[property^="og:"]',
  'meta[property^="article:"]',
].join(",");

export function readPageMetadata(doc: Document) {
  const meta = Array.from(
    doc.head.querySelectorAll<HTMLMetaElement>(pageMetaSelector),
    (tag) => ({
      key: tag.name || tag.getAttribute("property")!,
      content: tag.content,
    })
  );
  const schemas = Array.from(
    doc.querySelectorAll('main script[type="application/ld+json"]'),
    (script) => script.textContent
  );
  return { meta, schemas };
}
