import { fireEvent, render, screen } from "@testing-library/react";

import { SiteLinkAnalytics } from "../SiteLinkAnalytics";

const trackExternalLinkClick = jest.fn();
const trackInternalLinkClick = jest.fn();

jest.mock("@/lib/analytics", () => ({
  trackExternalLinkClick: (...args: unknown[]) =>
    trackExternalLinkClick(...args),
  trackInternalLinkClick: (...args: unknown[]) =>
    trackInternalLinkClick(...args),
}));

describe("SiteLinkAnalytics", () => {
  beforeEach(() => {
    trackExternalLinkClick.mockClear();
    trackInternalLinkClick.mockClear();
    window.history.pushState({}, "", "/blog/example/");
  });

  it("tracks delegated internal link clicks", () => {
    render(
      <>
        <SiteLinkAnalytics />
        <a href="/now/">Now</a>
      </>
    );

    fireEvent.click(screen.getByRole("link", { name: "Now" }));

    expect(trackInternalLinkClick).toHaveBeenCalledWith({
      current_path: "/blog/example/",
      destination_path: "/now/",
      link_text: "Now",
      link_url: "http://localhost/now/",
    });
    expect(trackExternalLinkClick).not.toHaveBeenCalled();
  });

  it("distinguishes file selection from opening and records the path before navigation", () => {
    render(
      <>
        <SiteLinkAnalytics />
        <a
          data-click-selects=""
          href="/#tools"
          onClick={(e) => {
            e.preventDefault();
            if (e.detail === 2) history.pushState({}, "", "/#tools");
          }}
        >
          Applications
        </a>
      </>
    );
    const link = screen.getByRole("link");
    fireEvent.click(link, { detail: 1 });
    expect(trackInternalLinkClick).not.toHaveBeenCalled();
    fireEvent.click(link, { detail: 2 });
    expect(trackInternalLinkClick).toHaveBeenCalledTimes(1);
    expect(trackInternalLinkClick).toHaveBeenCalledWith(
      expect.objectContaining({
        current_path: "/blog/example/",
        destination_path: "/#tools",
      })
    );
    fireEvent.click(link, { detail: 1, metaKey: true });
    expect(trackInternalLinkClick).toHaveBeenCalledTimes(2);
    expect(trackInternalLinkClick).toHaveBeenLastCalledWith(
      expect.objectContaining({ current_path: "/#tools" })
    );
  });

  it("tracks delegated external link clicks", () => {
    render(
      <>
        <SiteLinkAnalytics />
        <a href="https://github.com/aclyx">GitHub</a>
      </>
    );

    fireEvent.click(screen.getByRole("link", { name: "GitHub" }));

    expect(trackExternalLinkClick).toHaveBeenCalledWith({
      current_path: "/blog/example/",
      link_host: "github.com",
      link_text: "GitHub",
      link_url: "https://github.com/aclyx",
    });
    expect(trackInternalLinkClick).not.toHaveBeenCalled();
  });

  it("ignores same-page hash links", () => {
    render(
      <>
        <SiteLinkAnalytics />
        <a href="#section">Jump</a>
      </>
    );

    fireEvent.click(screen.getByRole("link", { name: "Jump" }));

    expect(trackExternalLinkClick).not.toHaveBeenCalled();
    expect(trackInternalLinkClick).not.toHaveBeenCalled();
  });
});
