import { render, screen, within } from "@testing-library/react";

import { WritingList } from "../WritingList";

describe("WritingList", () => {
  const posts = [
    {
      slug: "using-srcset",
      title: "Using srcSet",
      date: "2026-10-03",
      excerpt: "Use `srcSet` to serve smaller images.",
    },
    {
      slug: "trip-notes",
      title: "Trip Notes",
      date: "2025-09-12",
    },
  ];

  it("keeps every post in source order with one accessible link per article", () => {
    render(<WritingList posts={posts} />);

    const articles = screen.getAllByRole("article");
    expect(articles).toHaveLength(posts.length);
    articles.forEach((article, index) => {
      const links = within(article).getAllByRole("link");
      expect(links).toHaveLength(1);
      expect(links[0]).toHaveAccessibleName(posts[index].title);
      expect(links[0]).toHaveAttribute("href", `/blog/${posts[index].slug}/`);
      expect(article.querySelector("time")).toHaveAttribute(
        "datetime",
        posts[index].date
      );
    });
    expect(screen.getByText("Oct 3")).toBeInTheDocument();
    expect(
      screen.getAllByRole("heading", { level: 2 }).map((el) => el.textContent)
    ).toEqual(["2026", "2025"]);
    expect(screen.queryByText(/serve smaller images/)).not.toBeInTheDocument();
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });
});
