# Publishing and notifications

1. Use the [blog skill](../.agents/skills/blog-post-creator/SKILL.md) to review the article. To publish a reviewed draft in `content/posts/`, set `draft: false`. Keep its slug stable and check [visibility](../README.md#post-visibility).
2. Check the exported article, Writing, relevant topic pages, `out/sitemap.xml` and `out/feed.xml`. A listed post should have one feed item with the canonical article URL.
3. Merging into `main` triggers the [Pages deployment](../.github/workflows/build-deploy.yml). Confirm the live [deploy marker](https://alexleung.ca/deploy-meta.json) matches the deployed commit, then check the article and [live feed](https://alexleung.ca/feed.xml).

The subscribe form on Contact, Writing and article pages posts to follow.it.
The service polls RSS and emails subscribers. A live feed item confirms publication.
Email delivery happens separately. If notifications are missing, check the feed
for valid XML and the expected permalink before investigating the provider.
