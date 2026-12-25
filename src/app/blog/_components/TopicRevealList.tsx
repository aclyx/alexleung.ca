"use client";

import { useEffect, useState } from "react";

import { chipClassName } from "@/components/controlStyles";
import { Tag } from "@/components/Tag";

const TOPIC_LIST_ID = "blog-topic-list";
const INITIAL_VISIBLE_TOPIC_COUNT = 5;
const TOPIC_REVEAL_INCREMENT = 4;

export type TopicLink = {
  href: string;
  name: string;
};

export function TopicRevealList({ topics }: { topics: TopicLink[] }) {
  const [revealStartIndex, setRevealStartIndex] = useState<number | null>(null);
  const visibleCount =
    revealStartIndex === null
      ? INITIAL_VISIBLE_TOPIC_COUNT
      : revealStartIndex + TOPIC_REVEAL_INCREMENT;
  const visibleTopics = topics.slice(0, visibleCount);
  const revealCount = Math.min(
    TOPIC_REVEAL_INCREMENT,
    topics.length - visibleTopics.length
  );

  useEffect(() => {
    if (revealStartIndex === null) {
      return;
    }

    const links = document
      .getElementById(TOPIC_LIST_ID)
      ?.querySelectorAll<HTMLAnchorElement>("a");
    links?.[revealStartIndex]?.focus();
  }, [revealStartIndex]);

  if (topics.length === 0) {
    return null;
  }

  return (
    <div>
      <h2 id="topics" className="text-editorial-label mb-2">
        Topics
      </h2>
      <div id={TOPIC_LIST_ID} className="flex flex-wrap gap-2">
        {visibleTopics.map((topic, index) => {
          const isNewlyRevealed =
            revealStartIndex !== null && index >= revealStartIndex;

          return (
            <Tag
              key={topic.href}
              href={topic.href}
              className={isNewlyRevealed ? "topic-enter" : ""}
              style={
                isNewlyRevealed
                  ? {
                      animationDelay: `${(index - revealStartIndex) * 20}ms`,
                    }
                  : undefined
              }
            >
              {topic.name}
            </Tag>
          );
        })}
        {revealCount > 0 ? (
          <button
            type="button"
            aria-controls={TOPIC_LIST_ID}
            className={chipClassName(
              "border-control-border bg-surface text-muted transition-[background-color,border-color,color,translate] duration-200 ease-expo-out hover:border-accent-link/50 hover:bg-accent-secondary-soft hover:text-ink active:translate-y-px"
            )}
            onClick={() => setRevealStartIndex(visibleCount)}
          >
            View {revealCount} more
          </button>
        ) : null}
      </div>
    </div>
  );
}
