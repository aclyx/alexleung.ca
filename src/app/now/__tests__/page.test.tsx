import { render, screen } from "@testing-library/react";

import { NOW_CONTENT, NOW_PAGE_LAST_UPDATED_DISPLAY } from "@/constants/now";

import NowPage from "../page";

describe("Now page", () => {
  it("renders every shared entry in order and the shared update date", () => {
    const { container } = render(<NowPage />);

    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Now");
    expect(
      screen
        .getAllByRole("heading", { level: 2 })
        .map((heading) => heading.textContent)
    ).toEqual(NOW_CONTENT.entries.map((entry) => entry.title));
    expect(container.querySelector("time")).toHaveAttribute(
      "datetime",
      NOW_CONTENT.updatedAt
    );
    expect(container.querySelector("time")).toHaveTextContent(
      `Updated ${NOW_PAGE_LAST_UPDATED_DISPLAY}`
    );
    const moonwatch = screen.getByRole("link", { name: /Moonwatch/ });
    expect(moonwatch).toHaveAttribute("href", "/experimental/moonwatch/");
    expect(moonwatch.closest("p")).toHaveTextContent("calibre 3861");
  });

  it("links both books and names their authors", () => {
    render(<NowPage />);

    const bookLink = screen.getByRole("link", {
      name: "Reinforcement Learning from Human Feedback",
    });
    expect(bookLink).toHaveAttribute("href", "https://rlhfbook.com/");
    expect(bookLink).toHaveAttribute("rel", "noopener noreferrer");
    const memoirLink = screen.getByRole("link", { name: "Making It So" });
    expect(memoirLink).toHaveAttribute(
      "href",
      "https://www.simonandschuster.com/books/Making-It-So/Patrick-Stewart/9781982167738"
    );
    expect(memoirLink).toHaveAttribute("rel", "noopener noreferrer");
    expect(bookLink.closest("p")).toHaveTextContent(
      "I’m reading Reinforcement Learning from Human Feedback by Nathan Lambert and Making It So by Patrick Stewart."
    );
  });
});
