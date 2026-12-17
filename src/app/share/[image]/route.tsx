import { readFile } from "node:fs/promises";
import { join } from "node:path";

import { ImageResponse } from "next/og";

import sharp from "sharp";

import { cardSize, siteCards, topicCard } from "@/lib/seo/shareCards";
import { getAllTags } from "@/lib/tags";

export const dynamic = "force-static";
export const dynamicParams = false;

function cards() {
  return [
    ...Object.values(siteCards),
    ...getAllTags({ includeEmpty: true }).map(topicCard),
  ];
}

export function generateStaticParams() {
  return cards().map(({ name }) => ({ image: name + ".png" }));
}

const assets = join(process.cwd(), "public/assets/desktop");

function Stripes() {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        flex: 1,
        height: 36,
        justifyContent: "space-between",
      }}
    >
      {Array.from({ length: 6 }, (_, i) => (
        <div key={i} style={{ backgroundColor: "#111", height: 3 }} />
      ))}
    </div>
  );
}

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ image: string }> }
) {
  const { image } = await params;
  const card = cards().find(({ name }) => image === name + ".png");
  if (!card) return new Response(null, { status: 404 });

  // ImageResponse needs PNG or JPEG input. Use the desktop's existing artwork.
  const [cats, jersey, plex] = await Promise.all([
    sharp(join(assets, "cats.webp")).resize(510).png().toBuffer(),
    readFile(join(assets, "jersey.ttf")),
    readFile(join(assets, "plex.ttf")),
  ]);
  const border = "4px solid #111";
  const longestWord = Math.max(
    ...card.title.split(" ").map((word) => word.length)
  );
  const titleSize = Math.min(
    card.title.length > 10 ? 82 : 106,
    Math.floor(880 / longestWord)
  );
  const tile =
    '<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"><path fill="#666" d="M0 0h4v4H0zM4 4h4v4H4z"/></svg>';
  return new ImageResponse(
    <div
      style={{
        ...cardSize,
        display: "flex",
        padding: "60px 64px 72px 52px",
        color: "#111",
        backgroundColor: "white",
        fontFamily: "Jersey",
        backgroundImage: `url(data:image/svg+xml;base64,${Buffer.from(tile).toString("base64")})`,
        backgroundSize: "8px 8px",
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          width: "100%",
          backgroundColor: "white",
          border,
          boxShadow: "12px 12px 0 #111",
        }}
      >
        <div
          style={{
            display: "flex",
            gap: 20,
            alignItems: "center",
            padding: "0 18px",
            borderBottom: border,
            height: 73,
            fontSize: 50,
          }}
        >
          <div style={{ width: 36, height: 36, border }} />
          <Stripes />
          <span>alexleung.ca</span>
          <Stripes />
          <div style={{ display: "flex", width: 36, height: 36, border }}>
            <div
              style={{
                width: 18,
                height: 18,
                borderRight: border,
                borderBottom: border,
              }}
            />
          </div>
        </div>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            flex: 1,
            padding: "0 35px",
          }}
        >
          <img
            width={510}
            height={340}
            src={`data:image/png;base64,${cats.toString("base64")}`}
            alt=""
          />
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              width: 472,
              paddingLeft: 38,
            }}
          >
            <div style={{ fontSize: titleSize, lineHeight: 0.92 }}>
              {card.title}
            </div>
            <div
              style={{
                marginTop: 18,
                fontFamily: "Plex",
                fontSize: card.subtitle.length > 21 ? 36 : 32,
                lineHeight: 1.2,
              }}
            >
              {card.subtitle}
            </div>
          </div>
        </div>
      </div>
    </div>,
    {
      ...cardSize,
      fonts: [
        { name: "Jersey", data: jersey },
        { name: "Plex", data: plex },
      ],
    }
  );
}
