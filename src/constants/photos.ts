export const postAlbums: Record<string, string> = {
  "two-nights-in-desolation-wilderness": "Desolation Wilderness",
  "trip-to-southern-utah": "Southern Utah",
  "camping-indoors-in-san-francisco": "San Francisco",
};

const photoTitles: Record<string, string> = {
  "granite-lake-camp": "Granite Lake campsite",
  "upper-velma-morning": "Upper Velma Lake",
  "desolation-granite-trail": "Granite ridges",
  "zion-watchman": "Watchman Trail",
  "red-canyon-pink-ridge": "Pink Ledges Trail",
  "mossy-cave": "Mossy Cave",
  "ofland-airstream": "Airstream at Ofland",
  "lower-calf-creek": "Lower Calf Creek",
  "bryce-amphitheater-overlook": "Bryce Amphitheater",
  "bryce-hoodoo-wall": "Hoodoo windows",
  "bryce-hoodoos-clouds": "Hoodoos and clouds",
  "bryce-hoodoo-columns": "Hoodoos up close",
  "corona-heights-view": "Corona Heights Park",
};

export function getAlbumPhotos(slug: string, content: string) {
  const album = postAlbums[slug];
  if (!album) return [];
  return Array.from(
    content.matchAll(/^!\[([^\]]*)\]\((\/assets\/blog\/[^)]+\.webp)\)/gm),
    ([, alt, src], index) => {
      const key = src.slice(src.lastIndexOf("/") + 1, -".webp".length);
      return {
        key,
        album,
        alt,
        src,
        title: photoTitles[key] ?? album + " " + (index + 1),
      };
    }
  );
}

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
