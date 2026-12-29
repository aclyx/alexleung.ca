import type { Post } from "@/lib/blogApi";

import { PageLink } from "./PageLink";

type Entry = Pick<Post, "slug" | "title" | "date">;

const monthDay = new Intl.DateTimeFormat("en-US", {
  month: "short",
  day: "numeric",
  timeZone: "UTC",
});

export function WritingList({ posts }: { posts: Entry[] }) {
  const years = new Map<string, Entry[]>();
  for (const post of posts) {
    const year = post.date.slice(0, 4);
    const entries = years.get(year);
    if (entries) entries.push(post);
    else years.set(year, [post]);
  }
  return (
    <div className="-mb-8 space-y-8 md:-mb-11">
      {Array.from(years, ([year, entries]) => (
        <section key={year}>
          <h2 className="border-b border-control-border/70 pb-2.5 font-mono text-sm text-muted">
            {year}
          </h2>
          <div className="divide-y divide-line">
            {entries.map((post) => (
              <article key={post.slug}>
                <PageLink
                  className="group grid min-h-11 grid-cols-[54px_minmax(0,1fr)] items-baseline gap-x-3 py-3.5 sm:grid-cols-[76px_minmax(0,1fr)] sm:gap-x-4"
                  href={`/blog/${post.slug}/`}
                  aria-label={post.title}
                >
                  <time
                    className="font-mono text-[13px] whitespace-nowrap text-muted sm:text-sm"
                    dateTime={post.date}
                  >
                    {monthDay.format(new Date(post.date))}
                  </time>
                  <h3 className="font-serif text-xl leading-tight tracking-[-0.014em] text-pretty [overflow-wrap:anywhere] group-hover:text-accent-link group-hover:underline group-hover:underline-offset-4 sm:text-[22px]">
                    {post.title}
                  </h3>
                </PageLink>
              </article>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
