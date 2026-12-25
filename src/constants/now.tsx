import { ReactNode } from "react";

import ExternalLink from "@/components/ExternalLink";
import { MOONWATCH_PATH } from "@/constants/moonwatch";

export type NowEntryContent = {
  id: string;
  title: string;
  body: ReactNode;
};

const rlhfBook = (
  <ExternalLink href="https://rlhfbook.com/">
    <em>Reinforcement Learning from Human Feedback</em>
  </ExternalLink>
);

const makingItSo = (
  <ExternalLink href="https://www.simonandschuster.com/books/Making-It-So/Patrick-Stewart/9781982167738">
    <em className="whitespace-nowrap">Making It So</em>
  </ExternalLink>
);

export const NOW_CONTENT = {
  updatedAt: "2026-12-25",
  homePreview: (
    <>
      Currently reading: {rlhfBook} and {makingItSo}.
    </>
  ),
  entries: [
    {
      id: "chengdu",
      title: "Where I am",
      body: <p>I’m visiting Chengdu, China.</p>,
    },
    {
      id: "desktop",
      title: "A desktop for my website",
      body: (
        <p>
          I’m experimenting with a layout modeled on the early Macintosh. I can
          keep a post open in one window and try the program it describes in
          another.
        </p>
      ),
    },
    {
      id: "reading",
      title: "Currently reading",
      body: (
        <p>
          I’m reading {rlhfBook} by Nathan Lambert and {makingItSo} by Patrick
          Stewart.
        </p>
      ),
    },
    {
      id: "rust",
      title: "Revisiting Rust",
      body: (
        <p>
          I’m revisiting Rust after six years away, working through{" "}
          <ExternalLink href="https://rust-exercises.com/100-exercises/01_intro/00_welcome">
            <em>100 Exercises to Learn Rust</em>
          </ExternalLink>
          . In the age of coding agents, it’s refreshing to get back into the
          details of the code and solve the exercises myself.
        </p>
      ),
    },
    {
      id: "watches",
      title: "Mechanical watches",
      body: (
        <p>
          I’ve recently gotten into watches. I’m fascinated by the calibre 3861
          movement in my new Omega Speedmaster Professional, so I built{" "}
          <a className="text-accent-link underline" href={MOONWATCH_PATH}>
            a 3D model of the Moonwatch
          </a>
          .
        </p>
      ),
    },
  ],
} satisfies {
  updatedAt: string;
  homePreview: ReactNode;
  entries: NowEntryContent[];
};

export const NOW_PAGE_LAST_UPDATED_ISO = NOW_CONTENT.updatedAt;

export const NOW_PAGE_LAST_UPDATED_DISPLAY = new Intl.DateTimeFormat("en-US", {
  month: "long",
  day: "numeric",
  year: "numeric",
  timeZone: "UTC",
}).format(new Date(`${NOW_CONTENT.updatedAt}T00:00:00Z`));
