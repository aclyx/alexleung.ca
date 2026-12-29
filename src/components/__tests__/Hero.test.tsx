import { render, screen } from "@testing-library/react";

import { Hero } from "../Hero";

it("introduces Alex and links the cats to a listed article", () => {
  render(<Hero slugs={["article"]} />);
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
    "Alex Leung"
  );
  expect(screen.getByText(/I work on ChatGPT at OpenAI/)).toBeInTheDocument();
  expect(screen.getByRole("link", { name: /Ask the cats/ })).toHaveAttribute(
    "href",
    "/blog/article/"
  );
});
