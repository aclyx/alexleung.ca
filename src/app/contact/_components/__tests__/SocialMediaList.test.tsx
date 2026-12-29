import { render, screen } from "@testing-library/react";

import { SocialMediaList } from "../SocialMediaList";

describe("SocialMediaList", () => {
  it("groups the profile links in a named navigation", () => {
    render(<SocialMediaList />);
    expect(
      screen.getByRole("navigation", { name: "Profiles" })
    ).toBeInTheDocument();
  });

  it("renders the same profiles as the desktop", () => {
    render(<SocialMediaList />);
    expect(screen.getByLabelText("LinkedIn Profile")).toBeInTheDocument();
    expect(screen.getByLabelText("GitHub Profile")).toBeInTheDocument();
    expect(screen.getByLabelText("Work GitHub Profile")).toBeInTheDocument();
    expect(screen.getByLabelText("X (Twitter) Profile")).toBeInTheDocument();
    expect(screen.getByLabelText("Bluesky Profile")).toBeInTheDocument();
    expect(screen.getByLabelText("Instagram Profile")).toBeInTheDocument();
  });

  it("renders links with correct hrefs", () => {
    render(<SocialMediaList />);
    expect(screen.getByLabelText("LinkedIn Profile")).toHaveAttribute(
      "href",
      "https://www.linkedin.com/in/aclyx"
    );
    expect(screen.getByLabelText("GitHub Profile")).toHaveAttribute(
      "href",
      "https://www.github.com/aclyx"
    );
    expect(screen.getByLabelText("X (Twitter) Profile")).toHaveAttribute(
      "href",
      "https://www.x.com/aclyxpse"
    );
  });

  it("opens links in new tab with security attributes", () => {
    render(<SocialMediaList />);
    const linkedInLink = screen.getByLabelText("LinkedIn Profile");
    expect(linkedInLink).toHaveAttribute("target", "_blank");
    expect(linkedInLink).toHaveAttribute("rel", "noopener noreferrer me");
  });

  it("displays platform names without 'Profile' suffix", () => {
    render(<SocialMediaList />);
    expect(screen.getByText("LinkedIn")).toBeInTheDocument();
    expect(screen.getByText("GitHub")).toBeInTheDocument();
    expect(screen.getByText("Work GitHub")).toBeInTheDocument();
    expect(screen.getByText("X", { exact: true })).toBeInTheDocument();
    expect(screen.getByText("Bluesky")).toBeInTheDocument();
    expect(screen.getByText("Instagram")).toBeInTheDocument();
  });
});
