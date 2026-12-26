import { useEffect, useRef, useState } from "react";

import { EmailMe } from "@/app/contact/_components/EmailMe";
import ExternalLink from "@/components/ExternalLink";
import { FollowItSubscribeForm } from "@/components/FollowItSubscribeForm";
import { TrackedSocialLink } from "@/components/TrackedSocialLink";
import { NOW_CONTENT, NOW_PAGE_LAST_UPDATED_DISPLAY } from "@/constants/now";
import { currentWork } from "@/constants/profile";
import { data as profiles } from "@/constants/socialLinks";

import { animateCats } from "./animateCats";
import { BookmarkButton } from "./BookmarkButton";
import { useDesktop, type ContentProps } from "./context";
import { FileLink } from "./Finder";
import { isArrowKey, moveInGrid } from "./navigation";
import { Window } from "./Window";

export function Cats({ small = false }: { small?: boolean }) {
  const ink = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (ink.current) return animateCats(ink.current);
  }, []);
  return (
    <>
      <img
        src={
          small
            ? "/assets/desktop/cats-small.webp"
            : "/assets/desktop/cats.webp"
        }
        width={small ? 378 : 1536}
        height={small ? 252 : 1024}
        alt="Two cats sharing a desk with a compact computer"
        draggable={false}
      />
      <span ref={ink} className="cat-ink" aria-hidden="true" />
    </>
  );
}
export function Personal(props: ContentProps) {
  const { open, items } = useDesktop();
  const { id } = props.item;
  const posts = items.get("writing")?.members ?? [];
  return (
    <Window
      {...props}
      footer={
        <>
          <span>alexleung.ca</span>
          {id === "about" && <a href="/">Home</a>}
        </>
      }
    >
      {id === "about" ? (
        <div className="aboutinside">
          <button
            className="etching"
            title="Ask the cats for a random post"
            aria-label="Ask the cats for a random post"
            disabled={!posts.length}
            onClick={() =>
              open(posts[Math.floor(Math.random() * posts.length)])
            }
          >
            <Cats />
          </button>
          <div>
            <h1>Alex Leung</h1>
            <p>{currentWork}</p>
            <div className="inline">
              <a href="/blog/">Writing</a>
              <a href="/now/">Now</a>
              <a href="/contact/">Contact</a>
            </div>
          </div>
        </div>
      ) : id === "now" ? (
        <article className="paper">
          <h1>Now</h1>
          <p className="meta">Updated {NOW_PAGE_LAST_UPDATED_DISPLAY}</p>
          {NOW_CONTENT.entries.map((e) => (
            <section key={e.id} id={e.id}>
              <h2>{e.title}</h2>
              {e.body}
            </section>
          ))}
        </article>
      ) : (
        <article className="paper">
          <h1>Contact</h1>
          <EmailMe />
          <h2>Profiles</h2>
          <div className="profiles">
            {profiles.map((p) => (
              <TrackedSocialLink
                key={p.id}
                href={p.url}
                label={p.label}
                analyticsPlacement="contact_page"
                rel="noopener noreferrer me"
              >
                {p.label.replace(" Profile", "")} ↗
              </TrackedSocialLink>
            ))}
          </div>
          <p>
            <ExternalLink href="/feed.xml">RSS feed</ExternalLink>
          </p>
          <FollowItSubscribeForm analyticsPlacement="contact_page" />
        </article>
      )}
    </Window>
  );
}
export function Photos(props: ContentProps) {
  const { open, items, active, stepPhoto, patch } = useDesktop();
  const [zoom, setZoom] = useState(1);
  const collection = props.win.album ?? "";
  const current = props.item,
    play = !!props.win.playing;
  const photos = [...items.values()].filter((i) => i.photo);
  const list = photos.filter(
    (i) => !collection || i.photo?.album === collection
  );
  const index = list.findIndex((i) => i.id === current.id);
  const front = active === current.id && !props.win.shade;
  function advance(by: number, playing = false) {
    const next = list[(index + list.length + by) % list.length];
    stepPhoto(current.id, next.id, playing);
  }
  useEffect(() => {
    if (!front || !current.photo) return;
    function arrow(e: KeyboardEvent) {
      if (e.defaultPrevented || !isArrowKey(e)) return;
      if (
        e.target instanceof Element &&
        !e.target.matches("body, #main-content") &&
        !e.target.closest(".front.app-photo")
      )
        return;
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      advance(e.key === "ArrowLeft" ? -1 : 1);
    }
    window.addEventListener("keydown", arrow);
    return () => window.removeEventListener("keydown", arrow);
  });
  useEffect(() => {
    if (!play || !current.photo) return;
    function pause() {
      if (!front || document.hidden) patch(current.id, { playing: false });
    }
    pause();
    document.addEventListener("visibilitychange", pause);
    const timer = setTimeout(() => {
      if (front && !document.hidden) advance(1, true);
    }, 3600);
    return () => {
      clearTimeout(timer);
      document.removeEventListener("visibilitychange", pause);
    };
  });
  if (!current.photo)
    return (
      <Window
        {...props}
        toolbar={
          <div className="albumbar">
            <select
              aria-label="Photo collection"
              value={collection}
              onChange={(e) => patch(current.id, { album: e.target.value })}
            >
              <option value="">All photos</option>
              {[...new Set(photos.map((i) => i.photo?.album))].map((a) => (
                <option key={a}>{a}</option>
              ))}
            </select>
          </div>
        }
        footer={
          <span>
            {list.length} {list.length === 1 ? "photo" : "photos"}
          </span>
        }
      >
        <div
          className="contactsheet"
          onKeyDown={(e) => moveInGrid(e, "[data-file]")}
        >
          {list.map((i) => (
            <FileLink key={i.id} item={i}>
              <img loading="lazy" src={i.photo?.thumb} alt={i.detail} />
              <span>{i.name}</span>
            </FileLink>
          ))}
        </div>
      </Window>
    );
  const parent = items.get(current.parent ?? "");
  return (
    <Window
      {...props}
      toolbar={
        <div className="photobar">
          <button
            className="push min-w-11"
            aria-label="Previous photo"
            disabled={list.length < 2}
            onClick={() => advance(-1)}
          >
            <svg aria-hidden="true" width="20" height="18" fill="currentColor">
              <path d="M16 1 4 9l12 8z" />
            </svg>
          </button>
          <button
            className="push min-w-11"
            aria-label="Next photo"
            disabled={list.length < 2}
            onClick={() => advance(1)}
          >
            <svg aria-hidden="true" width="20" height="18" fill="currentColor">
              <path d="M4 1l12 8-12 8z" />
            </svg>
          </button>
          <button
            className="push"
            disabled={list.length < 2}
            onClick={() => patch(current.id, { playing: !play })}
          >
            {play ? "Pause" : "Play"}
          </button>
          <BookmarkButton id={current.id} />
          <div className="photozoom">
            <button
              className="push"
              aria-label="Zoom out"
              disabled={zoom <= 0.5}
              onClick={() => setZoom(Math.max(0.5, zoom - 0.25))}
            >
              −
            </button>
            <button
              aria-label="Reset zoom"
              title="Reset zoom"
              disabled={zoom === 1}
              onClick={() => setZoom(1)}
            >
              {zoom * 100}%
            </button>
            <button
              className="push"
              aria-label="Zoom in"
              disabled={zoom >= 4}
              onClick={() => setZoom(Math.min(4, zoom + 0.25))}
            >
              +
            </button>
          </div>
        </div>
      }
      footer={
        <>
          <span>
            {index + 1} of {list.length}
          </span>
          <button onClick={() => open("photos")}>Photos</button>
        </>
      }
    >
      <figure className="photograph">
        <img
          key={current.photo.src}
          width={current.photo.width}
          height={current.photo.height}
          style={{
            width: zoom * 100 + "%",
            maxWidth: "none",
            maxHeight: zoom === 1 ? "calc(100cqh - 100px)" : "none",
          }}
          src={current.photo.src}
          alt={current.detail}
        />
        <figcaption>
          {current.detail}
          <br />
          {parent && <FileLink item={parent} />}
        </figcaption>
      </figure>
    </Window>
  );
}
