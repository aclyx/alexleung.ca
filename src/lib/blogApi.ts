import fs from "fs";
import { join, relative, resolve } from "path";

import matter from "gray-matter";
import { z } from "zod";

const postsDirectory = join(process.cwd(), "content/posts");
const postBySlugCache = new Map<string, Post | null>();
const postSlugPattern = /^[a-z0-9-]+$/i;
const usePersistentCache = process.env.NODE_ENV !== "development";

let allPostsCache: Post[] | null = null;

type PostQueryOptions = {
  includeDrafts?: boolean;
};

type PostListQueryOptions = PostQueryOptions & {
  includeUnlisted?: boolean;
};

const PostFrontMatterSchema = z
  .object({
    title: z.string().trim().min(1, "title must be a non-empty string"),
    date: z.string().trim().min(1, "date must be a non-empty string"),
    updated: z.string().trim().min(1).optional(),
    excerpt: z.string().trim().min(1).optional(),
    coverImage: z.string().trim().min(1).optional(),
    coverAlt: z.string().trim().min(1).optional(),
    tags: z.array(z.string().trim().min(1)).default([]),
    series: z.string().trim().min(1).optional(),
    seriesOrder: z.number().int().positive().optional(),
    readingTimeMinutes: z.number().int().positive().optional(),
    draft: z.boolean().default(false),
    unlisted: z.boolean().default(false),
  })
  .strict();

export type Post = z.infer<typeof PostFrontMatterSchema> & {
  slug: string;
  content: string;
};

type PostField = keyof Post;
const POST_FIELD_SET = new Set([
  ...Object.keys(PostFrontMatterSchema.shape),
  "slug",
  "content",
]);

const isoDatePattern = /^\d{4}-\d{2}-\d{2}$/;

function assertValidDate(date: string, slug: string, key: "date" | "updated") {
  const parsedDate = new Date(`${date}T00:00:00.000Z`);

  if (
    !isoDatePattern.test(date) ||
    Number.isNaN(parsedDate.getTime()) ||
    parsedDate.toISOString().slice(0, 10) !== date
  ) {
    throw new Error(`Invalid ${key} in post "${slug}": ${date}`);
  }
}

function isFieldList(
  value: readonly string[] | PostListQueryOptions | undefined
): value is readonly string[] {
  return Array.isArray(value);
}

function resolvePostQuery(
  fieldsOrOptions?: readonly string[] | PostListQueryOptions,
  maybeOptions?: PostListQueryOptions
): {
  fields: readonly PostField[] | undefined;
  options: PostListQueryOptions | undefined;
} {
  if (!isFieldList(fieldsOrOptions)) {
    return {
      fields: undefined,
      options: fieldsOrOptions,
    };
  }

  const fields = fieldsOrOptions.map((field) => {
    if (!isPostField(field)) {
      throw new Error(`Unsupported post field requested: ${field}`);
    }
    return field;
  });
  return { fields, options: maybeOptions };
}

function parseFrontMatter(
  data: unknown,
  slug: string
): z.infer<typeof PostFrontMatterSchema> {
  const parsed = PostFrontMatterSchema.safeParse(data);

  if (!parsed.success) {
    const errors = parsed.error.issues
      .map((issue) => {
        const path =
          issue.path.length > 0 ? issue.path.join(".") : "front matter";

        return `${path}: ${issue.message}`;
      })
      .join("; ");

    throw new Error(`Invalid front matter in ${slug}.md: ${errors}`);
  }

  if (parsed.data.seriesOrder && !parsed.data.series) {
    throw new Error(
      `Invalid front matter in ${slug}.md: seriesOrder requires series`
    );
  }

  return parsed.data;
}

function parsePostBySlug(slug: string): Post | null {
  if (!postSlugPattern.test(slug)) {
    return null;
  }

  const fullPath = resolve(postsDirectory, `${slug}.md`);
  const relativePath = relative(postsDirectory, fullPath);

  if (relativePath.startsWith("..") || /[\\/]/.test(relativePath)) {
    return null;
  }

  let stat: fs.Stats;

  try {
    stat = fs.statSync(fullPath);
  } catch {
    return null;
  }

  if (!stat.isFile()) {
    return null;
  }

  const fileContents = fs.readFileSync(fullPath, "utf8");
  const { data, content } = matter(fileContents);
  const frontMatter = parseFrontMatter(data, slug);

  assertValidDate(frontMatter.date, slug, "date");

  if (frontMatter.updated) {
    assertValidDate(frontMatter.updated, slug, "updated");
  }

  return {
    ...frontMatter,
    slug,
    date: new Date(frontMatter.date).toISOString(),
    updated: frontMatter.updated
      ? new Date(frontMatter.updated).toISOString()
      : undefined,
    content,
  };
}

function getCachedPostBySlug(slug: string): Post | null {
  const realSlug = slug.replace(/\.md$/, "");

  if (!usePersistentCache) {
    return parsePostBySlug(realSlug);
  }

  if (postBySlugCache.has(realSlug)) {
    return postBySlugCache.get(realSlug) ?? null;
  }

  const post = parsePostBySlug(realSlug);

  postBySlugCache.set(realSlug, post);

  return post;
}

function getCachedAllPosts(): Post[] {
  if (usePersistentCache && allPostsCache) {
    return allPostsCache;
  }

  const posts = fs
    .readdirSync(postsDirectory)
    .map((slug) => getCachedPostBySlug(slug))
    .filter((post): post is Post => post !== null)
    .sort(
      (post1, post2) =>
        new Date(post2.date).getTime() - new Date(post1.date).getTime()
    );

  assertUniqueSeriesOrder(posts);

  if (usePersistentCache) {
    allPostsCache = posts;
  }

  return posts;
}

function assertUniqueSeriesOrder(posts: readonly Post[]) {
  const seen = new Map<string, Set<number>>();

  for (const post of posts) {
    if (!post.series || !post.seriesOrder) {
      continue;
    }

    const existing = seen.get(post.series) ?? new Set<number>();

    if (existing.has(post.seriesOrder)) {
      throw new Error(
        `Duplicate seriesOrder ${post.seriesOrder} in series "${post.series}"`
      );
    }

    existing.add(post.seriesOrder);
    seen.set(post.series, existing);
  }
}

type RelatedPost = Pick<
  Post,
  "slug" | "title" | "date" | "excerpt" | "coverImage"
>;

type SeriesPost = Required<Pick<Post, "slug" | "title" | "seriesOrder">>;

type SeriesNavigation = {
  name: string;
  currentPart: number;
  totalParts: number;
  parts: SeriesPost[];
  previousPost?: SeriesPost;
  nextPost?: SeriesPost;
};

type SeriesSummary = {
  name: string;
  count: number;
  firstPost: SeriesPost;
};

type GetRelatedPostsOptions = PostQueryOptions & {
  limit?: number;
};

const NON_TOPIC_TAGS = new Set(["Reflection", "Book Notes"]);

function getRelatedScore(target: Post, candidate: Post): number {
  const sharedTags = candidate.tags.filter((tag) => target.tags.includes(tag));
  const tagScore = sharedTags.length * 4;
  const seriesScore =
    target.series && candidate.series && target.series === candidate.series
      ? 2
      : 0;

  if (!sharedTags.some((tag) => !NON_TOPIC_TAGS.has(tag)) && !seriesScore) {
    return 0;
  }

  const daysDiff =
    Math.abs(
      new Date(target.date).getTime() - new Date(candidate.date).getTime()
    ) /
    (1000 * 60 * 60 * 24);
  const recencyScore = daysDiff <= 90 ? 1 : 0;

  return tagScore + seriesScore + recencyScore;
}

function isPostField(field: string): field is PostField {
  return POST_FIELD_SET.has(field);
}

function pickPostFields<T extends PostField>(post: Post, fields: readonly T[]) {
  return Object.fromEntries(fields.map((field) => [field, post[field]]));
}

function getSeriesPosts({ includeDrafts }: PostQueryOptions = {}) {
  const bySeries = new Map<string, SeriesPost[]>();
  for (const { series, seriesOrder, slug, title } of getAllPosts({
    includeDrafts,
  })) {
    if (!series || !seriesOrder) continue;
    const parts = bySeries.get(series) ?? [];
    parts.push({ slug, title, seriesOrder });
    bySeries.set(series, parts);
  }
  for (const parts of bySeries.values()) {
    parts.sort((a, b) => a.seriesOrder - b.seriesOrder);
  }
  return bySeries;
}

export function getPostBySlug(
  slug: string,
  options?: PostQueryOptions
): Post | null;
export function getPostBySlug<T extends PostField>(
  slug: string,
  fields: readonly T[],
  options?: PostQueryOptions
): Pick<Post, T> | null;
export function getPostBySlug(
  slug: string,
  fieldsOrOptions?: readonly string[] | PostQueryOptions,
  maybeOptions?: PostQueryOptions
) {
  const post = getCachedPostBySlug(slug);
  const { fields, options } = resolvePostQuery(fieldsOrOptions, maybeOptions);

  const includeDrafts = options?.includeDrafts ?? false;

  if (!post || (!includeDrafts && post.draft)) {
    return null;
  }

  if (!fields || fields.length === 0) {
    return post;
  }

  return pickPostFields(post, fields);
}

export function getAllPosts(options?: PostListQueryOptions): Post[];
export function getAllPosts<T extends PostField>(
  fields: readonly T[],
  options?: PostListQueryOptions
): Array<Pick<Post, T>>;
export function getAllPosts(
  fieldsOrOptions?: readonly string[] | PostListQueryOptions,
  maybeOptions?: PostListQueryOptions
) {
  const { fields, options } = resolvePostQuery(fieldsOrOptions, maybeOptions);
  const includeDrafts = options?.includeDrafts ?? false;
  const includeUnlisted = options?.includeUnlisted ?? false;
  const posts = getCachedAllPosts().filter(
    (post) =>
      (includeDrafts || !post.draft) && (includeUnlisted || !post.unlisted)
  );

  if (!fields || fields.length === 0) {
    return posts;
  }

  return posts.map((post) => pickPostFields(post, fields));
}

export function getSeriesNavigation(
  slug: string,
  options?: PostQueryOptions
): SeriesNavigation | null {
  const post = getPostBySlug(slug, options);

  if (!post?.series || !post.seriesOrder) {
    return null;
  }

  const seriesPosts = getSeriesPosts(options).get(post.series);

  if (!seriesPosts || seriesPosts.length <= 1) {
    return null;
  }

  const currentIndex = seriesPosts.findIndex(
    (seriesPost) => seriesPost.slug === post.slug
  );

  if (currentIndex === -1) {
    return null;
  }

  return {
    name: post.series,
    currentPart: currentIndex + 1,
    totalParts: seriesPosts.length,
    parts: seriesPosts,
    previousPost: seriesPosts[currentIndex - 1],
    nextPost: seriesPosts[currentIndex + 1],
  };
}

export function getSeriesSummaries(
  options?: PostQueryOptions
): SeriesSummary[] {
  return [...getSeriesPosts(options)]
    .filter(([, parts]) => parts.length > 1)
    .map(([name, parts]) => ({
      name,
      count: parts.length,
      firstPost: parts[0],
    }))
    .sort((a, b) => a.name.localeCompare(b.name));
}

export function getRelatedPosts(
  slug: string,
  options?: GetRelatedPostsOptions
): RelatedPost[] {
  const limit = options?.limit ?? 3;

  if (limit <= 0) {
    return [];
  }

  const allPosts = getAllPosts({
    includeDrafts: options?.includeDrafts ?? false,
  });
  const target = allPosts.find((post) => post.slug === slug);

  if (!target) {
    return [];
  }

  const scored = allPosts
    .filter((post) => post.slug !== slug)
    .map((candidate) => ({
      post: candidate,
      score: getRelatedScore(target, candidate),
    }))
    .filter((entry) => entry.score > 0)
    .sort((a, b) => {
      if (b.score !== a.score) {
        return b.score - a.score;
      }

      const dateDelta =
        new Date(b.post.date).getTime() - new Date(a.post.date).getTime();

      if (dateDelta !== 0) {
        return dateDelta;
      }

      return a.post.slug.localeCompare(b.post.slug);
    });

  return scored.slice(0, limit).map(({ post }) => ({
    slug: post.slug,
    title: post.title,
    date: post.date,
    excerpt: post.excerpt,
    coverImage: post.coverImage,
  }));
}
