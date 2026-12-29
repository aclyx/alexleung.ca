import { fireEvent, render, screen } from "@testing-library/react";

import Header from "../Header";
import { PageLink, PageVisit } from "../PageLink";

jest.mock("next/navigation", () => ({ usePathname: () => "/" }));

it("links to the directory without offering an unavailable desktop", () => {
  render(<Header />);
  expect(screen.getByRole("link", { name: "alexleung.ca" })).toHaveAttribute(
    "href",
    "/"
  );
  expect(screen.queryByRole("navigation")).not.toBeInTheDocument();
  expect(screen.queryByRole("button")).not.toBeInTheDocument();
});

it("opens the desktop on demand and carries a one-off visit across page links", () => {
  const open = jest.fn();
  render(
    <PageVisit value>
      <Header openDesktop={open} />
      <PageLink href="/blog/?topic=test#writing">Writing</PageLink>
      <PageLink href="#series">Series</PageLink>
    </PageVisit>
  );
  fireEvent.click(screen.getByRole("button", { name: "Open Desktop" }));
  expect(open).toHaveBeenCalledTimes(1);
  expect(screen.getByRole("link", { name: "alexleung.ca" })).toHaveAttribute(
    "href",
    "/?view=page"
  );
  expect(screen.getByRole("link", { name: "Writing" })).toHaveAttribute(
    "href",
    "/blog/?topic=test&view=page#writing"
  );
  expect(screen.getByRole("link", { name: "Series" })).toHaveAttribute(
    "href",
    "#series"
  );
});
