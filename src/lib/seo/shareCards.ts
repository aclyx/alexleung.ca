import type { TagEntry } from "@/lib/tags";

export const cardSize = { width: 1200, height: 630 };

export const siteCards = {
  home: {
    name: "home",
    title: "Alex Leung",
    subtitle: "Software engineer and writer",
  },
  writing: { name: "writing", title: "Writing", subtitle: "Alex Leung" },
  now: { name: "now", title: "Now", subtitle: "Alex Leung" },
  contact: { name: "contact", title: "Contact", subtitle: "Alex Leung" },
};

export function topicCard(tag: Pick<TagEntry, "slug" | "name">) {
  return {
    name: "topic-" + tag.slug,
    title: tag.name,
    subtitle: "Writing by Alex Leung",
  };
}

export function cardImage(card: typeof siteCards.home) {
  return {
    url: `/share/${card.name}.png`,
    ...cardSize,
    alt: `${card.title} · ${card.subtitle}. Two cats beside a computer in a desktop window.`,
  };
}
