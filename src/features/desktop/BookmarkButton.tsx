import { useDesktop } from "./context";

export function BookmarkButton({ id }: { id: string }) {
  const { bookmarks, command } = useDesktop();
  const saved = bookmarks.includes(id);
  return (
    <button
      className="push save"
      aria-pressed={saved}
      onClick={() => command("bookmark", id)}
    >
      {saved ? "Bookmarked" : "Bookmark"}
    </button>
  );
}
