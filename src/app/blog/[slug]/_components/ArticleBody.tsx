"use client";

import { useLayoutEffect, useRef } from "react";

import { ProseContent } from "@/components/ProseContent";
import { useArticleClips } from "@/components/useArticleClips";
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
  const text = useRef<HTMLDivElement>(null);
  useArticleClips(text, article.html);

  // Share the exported page's existing content before SiteView mounts the reader.
  useLayoutEffect(() => {
    rememberArticle(`/blog/${slug}/`, article);
  }, [slug, article]);
  return <ProseContent ref={text} html={article.html} size="lg" />;
}
