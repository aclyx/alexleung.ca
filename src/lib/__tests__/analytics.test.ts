async function loadAnalytics({ enabled }: { enabled: boolean }) {
  jest.resetModules();
  process.env.NEXT_PUBLIC_ENABLE_ANALYTICS = enabled ? "true" : "false";

  return import("../analytics");
}

describe("analytics helpers", () => {
  const originalAnalyticsEnv = process.env.NEXT_PUBLIC_ENABLE_ANALYTICS;

  beforeEach(() => {
    delete window.dataLayer;
    delete window.gtag;
  });

  afterEach(() => {
    process.env.NEXT_PUBLIC_ENABLE_ANALYTICS = originalAnalyticsEnv;
  });

  it("does not emit events when analytics are disabled", async () => {
    window.gtag = jest.fn();
    const { trackArticleEngagedRead } = await loadAnalytics({
      enabled: false,
    });

    trackArticleEngagedRead({
      minimumSeconds: 45,
      scrollDepth: 60,
      slug: "post",
      title: "Post",
    });

    expect(window.gtag).not.toHaveBeenCalled();
    expect(window.dataLayer).toBeUndefined();
  });

  it("emits article engagement events through gtag", async () => {
    window.gtag = jest.fn();
    const { trackArticleEngagedRead } = await loadAnalytics({
      enabled: true,
    });

    trackArticleEngagedRead({
      minimumSeconds: 45,
      scrollDepth: 60,
      slug: "post",
      title: "Post",
    });

    expect(window.gtag).toHaveBeenCalledWith("event", "article_engaged_read", {
      article_slug: "post",
      article_title: "Post",
      event_category: "engagement",
      minimum_seconds: 45,
      scroll_depth: 60,
    });
  });

  it("emits homepage section views as engagement events", async () => {
    window.gtag = jest.fn();
    const { trackHomeSectionView } = await loadAnalytics({ enabled: true });

    trackHomeSectionView("tools");

    expect(window.gtag).toHaveBeenCalledWith("event", "home_section_view", {
      event_category: "engagement",
      section_id: "tools",
    });
  });

  it("emits bounded explorer interactions as key events", async () => {
    window.gtag = jest.fn();
    const { trackExperimentInteraction } = await loadAnalytics({
      enabled: true,
    });

    trackExperimentInteraction("mandelbrot_explorer", "zoom_in", {
      source: "toolbar",
    });

    expect(window.gtag).toHaveBeenCalledWith(
      "event",
      "experiment_interaction",
      {
        action: "zoom_in",
        event_category: "key_event",
        experiment: "mandelbrot_explorer",
        source: "toolbar",
      }
    );
  });

  it("sends embedded tool events to just the desktop tag", async () => {
    const tool = document.createElement("iframe");
    tool.setAttribute("data-desktop-application", "");
    const send = jest.fn();
    document.body.append(tool);
    const desktop = tool.contentWindow!;
    desktop.gtag = send;
    const frame = jest
      .spyOn(window, "frameElement", "get")
      .mockReturnValue(tool);
    const parent = jest.spyOn(window, "parent", "get").mockReturnValue(desktop);
    try {
      window.gtag = jest.fn();
      const { trackExperimentInteraction } = await loadAnalytics({
        enabled: true,
      });
      trackExperimentInteraction("load_flow_workspace", "change_load");
      expect(window.gtag).not.toHaveBeenCalled();
      expect(send).toHaveBeenCalledTimes(1);
      expect(send).toHaveBeenCalledWith(
        "event",
        "experiment_interaction",
        expect.objectContaining({
          action: "change_load",
          experiment: "load_flow_workspace",
        })
      );
      tool.removeAttribute("data-desktop-application");
      trackExperimentInteraction("load_flow_workspace", "change_load");
      expect(send).toHaveBeenCalledTimes(1);
      expect(window.gtag).toHaveBeenCalledTimes(1);
    } finally {
      frame.mockRestore();
      parent.mockRestore();
      tool.remove();
    }
  });

  it("falls back to dataLayer when gtag is not ready", async () => {
    window.dataLayer = [];
    const { trackExternalLinkClick } = await loadAnalytics({
      enabled: true,
    });

    trackExternalLinkClick({
      current_path: "/blog/post/",
      link_host: "example.com",
      link_text: "Example",
      link_url: "https://example.com",
    });

    expect(window.dataLayer).toEqual([
      [
        "event",
        "external_link_click",
        {
          current_path: "/blog/post/",
          event_category: "navigation",
          link_host: "example.com",
          link_text: "Example",
          link_type: "external",
          link_url: "https://example.com",
          outbound: true,
        },
      ],
    ]);
  });
});
