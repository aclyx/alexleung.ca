export const postAlbums: Record<string, string> = {
  "two-nights-in-desolation-wilderness": "Desolation Wilderness",
  "trip-to-southern-utah": "Southern Utah",
  "camping-indoors-in-san-francisco": "San Francisco",
};

// Keep each key stable. It forms the shareable URL /#photo-<key>.
export const extraPhotos: readonly {
  key: string;
  album: string;
  title: string;
  alt: string;
  src: string;
  width: number;
  height: number;
  thumb?: string;
}[] = [
  {
    key: "art-studio",
    album: "Portraits",
    title: "In the studio",
    alt: "Alex Leung in a striped sweater beside a jar of paintbrushes in an art studio",
    src: "/assets/alex_vibing.webp",
    width: 1536,
    height: 1024,
  },
  {
    key: "mountain-portrait",
    album: "Portraits",
    title: "Above the lake",
    alt: "Alex Leung in a suit overlooking a mountain lake",
    src: "/assets/alex_mountain.webp",
    width: 2048,
    height: 1366,
  },
];
