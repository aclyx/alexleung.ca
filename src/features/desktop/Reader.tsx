import { memo, useEffect, useMemo, useRef, useState } from "react";

import { CoverImage } from "@/components/CoverImage";
import { FollowItSubscribeForm } from "@/components/FollowItSubscribeForm";
import { ProseContent } from "@/components/ProseContent";
import { useArticleClips } from "@/components/useArticleClips";
import {
  trackArticleEngagedRead,
  trackArticleScrollDepth,
} from "@/lib/analytics";
import { formatIsoDateForDisplay } from "@/lib/date";

import { BookmarkButton } from "./BookmarkButton";
import { useDesktop, type ContentProps } from "./context";
import { cachedArticle, loadArticle } from "./documents";
import { FileLink } from "./Finder";
import { articleReferences, type Item } from "./items";
import { read } from "./storage";
import { Window } from "./Window";
import { maxTextSize, minTextSize } from "./windows";

import "katex/dist/katex.min.css";

const Text = memo(function Text({ html }: { html: string }) {
  return <ProseContent className="bodytext" html={html} />;
});

function prepare(html: string, item: Item) {
  const slug = item.id;
  const template = document.createElement("template");
  template.innerHTML = html;
  const root = template.content;
  for (const ref of articleReferences) {
    if (ref.parent !== slug) continue;
    for (const link of root.querySelectorAll(`a[href="${ref.source}"]`)) {
      link.setAttribute("href", ref.path);
      link.removeAttribute("target");
      link.removeAttribute("rel");
    }
  }
  for (const img of root.querySelectorAll("img")) {
    if (img.hasAttribute("data-print-poster")) continue;
    if (img.id) img.id = slug + "-" + img.id;
    if (img.loading === "lazy") {
      img.removeAttribute("fetchpriority");
      if (img.sizes) img.sizes = "auto, " + img.sizes;
    }
    const photo = item.post?.photos.find((p) => p.alt === img.alt);
    if (!photo || img.closest("a")) continue;
    const image = img.closest("picture") ?? img;
    const link = document.createElement("a");
    link.href = item.path + "#photo-" + photo.key;
    image.replaceWith(link);
    link.append(image);
  }
  const headings = Array.from(root.querySelectorAll("h2,h3"), (h, i) => {
    const key = h.id || "section-" + (i + 1);
    h.id = slug + "-" + key;
    return { title: h.textContent, key };
  });
  return { html: template.innerHTML, headings };
}

export function Reader(props: ContentProps) {
  const { item, win } = props;
  const { items, command, active, patch } = useDesktop();
  const [data, setData] = useState(() =>
      item.path ? cachedArticle(item.path) : undefined
    ),
    [opening, setOpening] = useState(false),
    [failed, setFailed] = useState(false);
  const [finding, setFinding] = useState(false),
    [term, setTerm] = useState(""),
    [match, setMatch] = useState("");
  const text = useRef<HTMLDivElement>(null),
    percent = useRef<HTMLSpanElement>(null);
  const id = item.id,
    front = active === id && !win.shade;
  const [resume, setResume] = useState(() =>
    win.scroll || win.anchor ? 0 : read<number>("progress." + id, 0)
  );
  const metrics = useRef({ time: 0, seen: 0, engaged: false });
  useEffect(() => {
    if (data || failed || !item.path) return;
    let closed = false;
    const timer = window.setTimeout(() => setOpening(true), 200);
    loadArticle(item.path).then(
      (doc) => {
        if (!closed) setData(doc);
      },
      () => {
        if (!closed) setFailed(true);
      }
    );
    return () => {
      closed = true;
      window.clearTimeout(timer);
    };
  }, [data, failed, item.path]);
  const body = useMemo(() => prepare(data?.html ?? "", item), [data, item]);
  useArticleClips(text, body.html, front && !win.hidden);
  useEffect(() => {
    if (!front || !data) return;
    const timer = setInterval(() => {
      if (document.hidden) return;
      const m = metrics.current;
      if (++m.time >= 45 && m.seen >= 50 && !m.engaged) {
        m.engaged = true;
        trackArticleEngagedRead({
          slug: id,
          title: item.name,
          minimumSeconds: 45,
          scrollDepth: Math.round(m.seen),
        });
      }
    }, 1000);
    return () => clearInterval(timer);
  }, [front, id, item.name, data]);
  const pointer = useRef(0);
  function find(step: number) {
    if (!text.current || !term) return;
    const walker = document.createTreeWalker(
      text.current,
      NodeFilter.SHOW_TEXT
    );
    const ranges: Range[] = [];
    const search = term.toLowerCase();
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (node.parentElement?.closest("math")) continue;
      const value = (node.textContent ?? "").toLowerCase();
      for (
        let i = value.indexOf(search);
        i !== -1;
        i = value.indexOf(search, i + search.length)
      ) {
        const range = document.createRange();
        range.setStart(node, i);
        range.setEnd(node, i + search.length);
        ranges.push(range);
      }
    }
    if (!ranges.length) {
      setMatch("No results");
      return;
    }
    const n = (pointer.current + step + ranges.length) % ranges.length;
    const range = ranges[n],
      selection = window.getSelection();
    selection?.removeAllRanges();
    selection?.addRange(range);
    const container = text.current.closest(".scroll");
    if (container)
      container.scrollTop +=
        range.getBoundingClientRect().top -
        container.getBoundingClientRect().top -
        container.clientHeight / 3;
    setMatch(n + 1 + " of " + ranges.length);
    pointer.current = n;
  }
  const post = item.post;
  if (!post) return null;
  const size = win.fontSize ?? 17;
  const toolbar = (
    <>
      <div className="docbar">
        <a className="backlink" href="/blog/">
          Writing
        </a>
        <span className="spacer" />
        <BookmarkButton id={id} />
        <button
          className="push type"
          aria-label="Smaller text"
          disabled={size <= minTextSize}
          onClick={() =>
            patch(id, { fontSize: Math.max(minTextSize, size - 1) })
          }
        >
          A−
        </button>
        <button
          className="push type"
          aria-label="Larger text"
          disabled={size >= maxTextSize}
          onClick={() =>
            patch(id, { fontSize: Math.min(maxTextSize, size + 1) })
          }
        >
          A+
        </button>
        <button
          className="push"
          aria-pressed={!!win.reader}
          onClick={() => command("reader", id)}
        >
          {win.reader ? "Exit Reader" : "Reader"}
        </button>
      </div>
      {finding && (
        <div className="findtext">
          <input
            autoFocus
            type="search"
            aria-label="Find in article"
            value={term}
            onChange={(e) => {
              setTerm(e.target.value);
              pointer.current = -1;
              setMatch("");
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter") find(e.shiftKey ? -1 : 1);
              if (e.key === "Escape") setFinding(false);
            }}
          />
          <output>{match}</output>
          <button
            className="push"
            disabled={!term || !data}
            onClick={() => find(1)}
          >
            Next
          </button>
          <button onClick={() => setFinding(false)}>Done</button>
        </div>
      )}
    </>
  );
  return (
    <Window
      {...props}
      ready={!!data || failed}
      toolbar={toolbar}
      footer={
        <>
          {data && resume > 0 && !win.anchor ? (
            <button
              onClick={() => {
                const el = text.current?.closest<HTMLElement>(".scroll");
                if (!el) return;
                el.scrollTop = resume;
                el.focus({ preventScroll: true });
                setResume(0);
              }}
            >
              Resume reading
            </button>
          ) : (
            <span ref={percent}>0%</span>
          )}
          <button onClick={() => command("copy", id)}>Copy Link</button>
          <button data-find onClick={() => setFinding(!finding)}>
            Find…
          </button>
        </>
      }
      onScroll={(el) => {
        if (!data || !text.current) return;
        if (resume && el.scrollTop > 0) setResume(0);
        const top = el.getBoundingClientRect().top,
          bottom = text.current.getBoundingClientRect().bottom;
        const range = bottom - top + el.scrollTop - el.clientHeight;
        const progress = Math.min(
          100,
          Math.max(0, range > 0 ? (100 * el.scrollTop) / range : 100)
        );
        if (percent.current)
          percent.current.textContent = Math.round(progress) + "%";
        if (!front || document.hidden) return;
        const depth = Math.min(
          100,
          (100 * (el.scrollTop + el.clientHeight)) /
            Math.max(1, range + el.clientHeight)
        );
        for (const threshold of [50, 90] satisfies (50 | 90)[])
          if (metrics.current.seen < threshold && depth >= threshold)
            trackArticleScrollDepth({
              slug: id,
              title: item.name,
              depth: threshold,
            });
        metrics.current.seen = Math.max(metrics.current.seen, depth);
      }}
    >
      <article className="paper" style={{ fontSize: size }}>
        <div className="meta">
          {formatIsoDateForDisplay(post.date)} · {post.minutes} min read
        </div>
        <h1 id={id + "-post-title"}>{post.title}</h1>
        <div className="meta topics">
          {[
            ...(post.series ? ["series-" + post.series] : []),
            ...post.tags.map((t) => "tag-" + t),
          ].map((k) => {
            const file = items.get(k);
            return file && <FileLink key={k} item={file} />;
          })}
        </div>
        {post.cover && <CoverImage {...post.cover} priority={front} />}
        {failed ? (
          <a href={item.path + "?view=page"}>Open the full article</a>
        ) : !data ? (
          opening && <p role="status">Opening…</p>
        ) : (
          <>
            {body.headings.length > 1 && (
              <div className="contents">
                <details>
                  <summary>Contents</summary>
                  {body.headings.map((h) => (
                    <a key={h.key} href={item.path + "#" + h.key}>
                      {h.title}
                    </a>
                  ))}
                </details>
              </div>
            )}
            <div ref={text}>
              <Text html={body.html} />
            </div>
            <nav className="series-links">
              {[data.previous, data.next].map((slug, i) => {
                const file = slug && items.get(slug);
                return file ? (
                  <FileLink key={slug} item={file}>
                    {i ? "Next" : "Previous"} · {file.name}
                  </FileLink>
                ) : null;
              })}
            </nav>
            <FollowItSubscribeForm
              idPrefix={id + "-"}
              analyticsPlacement="blog_post"
            />
            {data.related.length > 0 && (
              <section>
                <h2>Related posts</h2>
                {data.related.map((slug) => {
                  const file = items.get(slug);
                  return (
                    file && (
                      <p key={slug}>
                        <FileLink item={file} />
                      </p>
                    )
                  );
                })}
              </section>
            )}
          </>
        )}
      </article>
    </Window>
  );
}
