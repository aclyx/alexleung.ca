import { render, screen } from "@testing-library/react";

import { PageShell } from "../PageShell";

describe("PageShell", () => {
  it("composes page header content", () => {
    const { container } = render(
      <PageShell
        title="Page title"
        titleId="section-anchor"
        eyebrow="Eyebrow"
        description="Description"
        metadata="Metadata"
        headerRail="prose"
      >
        <p>Page content</p>
      </PageShell>
    );

    const heading = screen.getByRole("heading", {
      level: 1,
      name: "Page title",
    });
    expect(heading).toHaveAttribute("id", "section-anchor");
    expect(heading).toHaveClass("text-page-title");
    expect(screen.getByText("Eyebrow")).toBeInTheDocument();
    expect(screen.getByText("Description")).toBeInTheDocument();
    expect(screen.getByText("Metadata")).toBeInTheDocument();
    expect(container.querySelector("header")).toHaveClass("max-w-3xl");
    expect(screen.getByText("Page content")).toBeInTheDocument();
  });

  it("uses the content rail and omits empty header slots by default", () => {
    const { container } = render(<PageShell title="Contact">Body</PageShell>);
    const header = container.querySelector("header");
    expect(header).toHaveClass("section-center");
    expect(header?.textContent).toBe("Contact");
    expect(header?.querySelector("p")).toBeNull();
  });
});
