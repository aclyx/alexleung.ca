"use client";

import { useLayoutEffect } from "react";

import { ProseContent } from "@/components/ProseContent";
import {
  rememberArticle,
  type ArticleDocument,
} from "@/features/desktop/documents";

export function ArticleBody({
  slug,
  article,
}: {
  slug: string;
  article: ArticleDocument;
}) {
  // Share the exported page's existing content before SiteView mounts the reader.
  useLayoutEffect(() => {
    rememberArticle(`/blog/${slug}/`, article);
  }, [slug, article]);
  return <ProseContent html={article.html} size="lg" />;
}
