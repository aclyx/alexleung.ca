export type ArticleDocument = {
  html: string;
  previous?: string;
  next?: string;
  related: string[];
};

// A tab only needs a few recent posts. Open windows keep their own references.
const recent = new Map<string, ArticleDocument>();
const pending = new Map<string, Promise<ArticleDocument>>();

export function rememberArticle(path: string, article: ArticleDocument) {
  recent.delete(path);
  recent.set(path, article);
  if (recent.size > 8) recent.delete(recent.keys().next().value!);
}

export function cachedArticle(path: string) {
  return recent.get(path);
}

export function loadArticle(path: string) {
  const article = recent.get(path);
  if (article) return Promise.resolve(article);
  const existing = pending.get(path);
  if (existing) return existing;

  const request = fetch(path + "document.json")
    .then((response): Promise<ArticleDocument> => {
      if (!response.ok) throw Error("Could not load article");
      return response.json();
    })
    .then((data) => {
      rememberArticle(path, data);
      return data;
    })
    .finally(() => pending.delete(path));
  pending.set(path, request);
  return request;
}
