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
  thumb?: string;
}[] = [
  {
    key: "art-studio",
    album: "Portraits",
    title: "Art studio",
    alt: "Alex Leung in an art studio",
    src: "/assets/alex_vibing.webp",
  },
];
