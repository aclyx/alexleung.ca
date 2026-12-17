# Design System

This guide records the durable interface rules for alexleung.ca. The source of
truth remains [`tailwind.config.mjs`](../tailwind.config.mjs),
[`src/app/globals.css`](../src/app/globals.css), and the shared components under
[`src/components/`](../src/components/).

## Alex’s Desktop

The default interface lives in [the desktop feature](../src/features/desktop/).
Keep window styles inside `.classic` in [desktop.css](../src/features/desktop/desktop.css).
Jersey 10 labels the controls. IBM Plex Mono sets compact data like dates. Use
the normal prose and math renderers in Reader. Check narrow windows on wide
screens as well as phone sizes. A window can be much smaller than the viewport.

Control Panels → Appearance offers System 7 blue (the default), System 6,
Mac OS 8 Platinum, and Classic. Classic keeps the original six desktop
patterns and Color accents. Profiles with a saved pattern or color setting
and no theme open in Classic. Keep these settings when changing themes.
The startup script in `SiteView.tsx` should show the same wallpaper as the
mounted desktop, including for those older profiles.

System 7 blue uses a solid `#899fc4` desktop and `#203e88` selection. In the
three new themes, stripe only the front title bar. Keep a visible outline
around the inactive selection and a separate inset ring for keyboard focus.
Underline links and use an opaque search hint. Leave embedded apps and the
standard page palette independent of the desktop theme.

In System 7 blue and Platinum, darken selected icons without inverting their
colors. Give them a light outline on dark Finder rows and in the open app
switcher. Match the Stickies icon to the pale yellow note paper.

On wide screens, start with Writing, About Alex and Preview. A click selects a
file and updates Preview. A double-click or Return opens it. Ordinary links
open on one click. At 680px and below, use a touch launcher and one visible
window by default. Keep Switch and Close reachable. Test both mouse and
keyboard operation after changing the title bar, resize grip or menus.

Keep the two cats in About Alex independent of any particular essay. The
illustration opens a random listed post, including when reduced motion is on.
Use the static image as the resting pose for the eyelids and tail.

## Standard pages

The site is a personal homepage and writing archive. Let the writing, a current
reading note, and occasional photographs carry its character. Use Georgia for
page titles and editorial headings, a system sans-serif for body copy, and quiet
rules to separate sections. Keep work history compact and navigation visible.
Avoid giving every subject the same card, illustration, or introductory label.

## Shared Content

Edit `NOW_CONTENT.homePreview`, `NOW_CONTENT.entries`, and
`NOW_CONTENT.updatedAt` in [`src/constants/now.tsx`](../src/constants/now.tsx)
to update Home and Now. The homepage uses a compact reading line beneath the
introduction; Now renders all entries. Keep their reading details consistent
and the Now update date tied to content changes. `WritingList` receives post
titles and excerpts from blog frontmatter, so they stay consistent across the
homepage and archive.
Contact and the shared footer use profile URLs from
[`src/constants/socialLinks.tsx`](../src/constants/socialLinks.tsx).

## Color

The interface is light-only: warm paper, cool slate text, and one blue accent.

| Token                   | Value     | Use                                           |
| ----------------------- | --------- | --------------------------------------------- |
| `paper`                 | `#faf9f5` | Page and focus-ring offset background         |
| `surface`               | `#ffffff` | Cards, forms, and contained controls          |
| `ink`                   | `#202936` | Primary text                                  |
| `muted`                 | `#58616d` | Supporting copy and metadata                  |
| `line`                  | `#d3d5d5` | Dividers, card borders, and quiet underlines  |
| `control-border`        | `#858c95` | Visible boundaries for controls and inputs    |
| `canvas`                | `#030712` | Dark rendering areas such as the Mandelbrot   |
| `accent.link`           | `#285296` | Links, active states, and restrained emphasis |
| `accent.link-hover`     | `#1d3d72` | Link and primary-action hover states          |
| `accent.secondary-soft` | `#e8edf4` | Selected, hover, and chip backgrounds         |
| `accent.success`        | `#39714c` | Success badges                                |
| `accent.warning`        | `#80571d` | Warning badges                                |
| `accent.info`           | `#315f70` | Informational badges                          |

Use semantic tokens instead of raw color values. Accent colors should help with
orientation and interaction; they should not become large decorative fields.
On a dark `canvas` surface, a `paper` focus ring is the intentional inverse-
surface exception so keyboard focus retains strong contrast.

## Typography

The site pairs Georgia with Tailwind's system sans-serif stack. Dates and the
domain wordmark use the system monospace stack. Prefer the semantic utilities
defined in `globals.css` for recurring roles:

- `text-body-sm`: `text-sm md:text-base`
- `text-body`: `text-base`
- `text-body-lg`: `text-lg md:text-xl`
- `text-heading-sm`: `text-lg md:text-xl`
- `text-eyebrow`: small uppercase context label with restrained tracking
- `text-page-title`: Georgia, 42px on mobile and 52px at `md`, normal weight,
  tight leading and restrained negative tracking
- `text-editorial-heading`: Georgia, 24px, normal weight, for writing titles
  and reading sections
- `text-editorial-label`: 14px medium-weight sans-serif for short section labels
- `text-hero-title`: the same Georgia sizing and weight as `text-page-title`
- `text-hero-description`: `text-lg md:text-xl lg:text-2xl`

`Title` is the page-title `h1`. `PageHeader` composes it with optional eyebrow,
description, and metadata content on either content or prose rails. `PageShell`
uses that header when its `title` prop is present. Sections and filter groups
are labeled with `text-editorial-label`; dates and tool fields use
`font-mono text-xs text-muted`. Reserve `text-eyebrow` for page-level context,
such as the 404 status and topic pages. `text-heading-sm` titles panels inside
the browser tools; titles of posts and tools elsewhere use
`text-editorial-heading`.

[ProseContent](../src/components/ProseContent.tsx) uses normal-weight Georgia
headings. Keep sizing explicit at the call site. Enlarging all prose at `md`
used to give secondary notes the same prominence as article copy.

- Omit `size` for base prose.
- Use `size="sm"` to keep notes and footers small at every breakpoint.
- Use `size="lg"` for article bodies that should grow at `md` and above.

Prefer the semantic utilities above. Tailwind has no default `text-md`.
Check both mobile and desktop widths after changing typography or line length.
Keep display type out of compact cards. Blog code blocks use an `ink` background
and `paper` text, while inline code stays on the light surface.

## Layout And Spacing

- The header stays in document flow; it does not cover content during scrolling.
- `.section-center` is the standard content container: full width, `1120px`
  maximum, with `px-5 sm:px-6 lg:px-8` gutters.
- `ResponsiveContainer` has two explicit rails. `content` uses
  `.section-center`; `prose` uses `max-w-3xl` with mobile and small-screen
  gutters. There is no separate `wide` variant.
- `PageShell` supplies two rem of top padding on mobile and 2.75rem at `md`,
  with four rem of bottom space on mobile and six rem at `md`.
- When `PageShell` renders a title, it delegates to `PageHeader` and applies the
  standard gap before the body. Use `headerRail="prose"` for article-shaped
  pages and the default content rail elsewhere.
- The homepage introduction pairs the name, a short line, the reading note, and
  a "Previously at" line with one photograph that links to its post. From `md`
  the photo sits beside the text; on mobile it follows the text. Selected
  writing and browser tools follow as full-width sections separated by
  dividers.

Prefer open sections and dividers over wrapping every region in a card. At each
breakpoint, check line length and column balance rather than preserving a
desktop composition mechanically.

Contact keeps email, a copy action, and profile links together, with 24px gaps
between sections. The shared subscription form uses a divider and an editorial
heading on Contact, the writing archive, and individual posts. Inputs and actions
stack on mobile and share a row from `sm` upward.

The footer provides GitHub, LinkedIn, X, RSS, and Contact on every page. Keep
these as text links with 44px targets; the name sits above the links on mobile.

Every post list (the homepage, the writing archive, topic archives, and related
posts) uses `WritingList`: a monospace date, a serif title, the excerpt, and a
small decorative cover thumbnail. From `md` the date and thumbnail sit in side
columns; on mobile the date sits above a title-and-thumbnail line and the
excerpt spans the full row so it stays wide enough to read. Article covers fill
a 16:9 frame with `object-cover`, without a tinted background or border, and
load with priority because they are usually the largest element above the fold.
A post without a cover omits both the article image and the list thumbnail.

In a series post, the header metadata adds one line naming the part and series.
Previous and next links sit after the article body, before the tags.

The 404 page uses the standard page rail, a small status label, and direct Home
and Writing links. The RSS browser view follows the same paper palette and serif
hierarchy, with a selectable feed address and a link back to Writing. Its
stylesheet resolves on the feed's own origin so local previews match production.

## Surfaces And Controls

`Surface` is the shared card primitive:

- Static surfaces use `border-line bg-surface rounded-xl border shadow-sm`.
- Interactive surfaces add a restrained border, background, shadow, and
  `-translate-y-0.5` hover response plus an accent focus ring.
- On coarse pointers, full-card links may use a one-pixel pressed response.
  Keep this feedback off inline links and other reading surfaces.
- Padding belongs in the component's `padding` prop when one of the standard
  `sm`, `md`, or `lg` options fits. Use `responsive` for `p-5 sm:p-6 md:p-8` on
  content surfaces that need to breathe more as the viewport grows.

Homepage browser tools use interactive `Surface` cards from
`BROWSER_TOOLS` in [`src/constants/browserTools.ts`](../src/constants/browserTools.ts):
a preview image, a monospace field label, the tool name, and one line of
description. The featured tool spans two columns from `sm`. Preview images are
WebP files under `public/assets/tools/`.

Use `actionClassNames` for links and buttons that share control styling. It
provides `primary`, `secondary`, and `quiet` variants in `sm` and `md` sizes,
including a stable 44px minimum height, shared focus treatment, disabled state,
and a one-pixel pressed response. Use `fieldClassNames` for text inputs and
selects so border, focus, disabled, and minimum-height behavior stay aligned.
Use `control-border`, rather than the quieter divider token, where a control
boundary needs to be easy to find.

`fieldClassNames({ kind: "range" })` styles native sliders with the same 44px
target, accent focus ring, and disabled treatment. Use
`controlLabelClassNames` for stacked labels above fields or `layout: "inline"`
for checkbox rows; typography and section spacing stay with the caller.

`LinkText` supplies the shared underline, color, and keyboard focus treatment.
Use `standalone` for 44px navigation targets. Dense link lists can opt into
`standalone="compact"`: 32px rows at `md` and above with a fine pointer, and
44px on mobile or coarse-pointer devices. A link inside a wrapping sentence,
such as Now in the homepage reading line, can use `standalone="inline"`: padding
brings its target to 44px while it stays inline, so line spacing does not
change. Do not add
extra vertical gaps between those rows.

For native `details` disclosures, compose `disclosureSummaryClassNames` with
`DisclosureIndicator`. This preserves the same target size and focus treatment,
hides the browser-specific marker, and rotates one shared indicator when open.
Put the label first and the indicator after it, and add `group` to the
`details` element so the indicator can rotate. The writing archive shows its
topics and series directly in the page header rather than behind a disclosure.

Use `Chip` for pill-shaped labels, `Tag` for topic links, and `Badge` for
semantic status. Cards that look clickable must make the full surface keyboard
and pointer accessible. Hover, focus, pressed, loading, and feedback states must
not resize controls or reflow nearby content.

Radii should reflect scale: `rounded-md` for compact controls, `rounded-lg` for
buttons and smaller media, `rounded-xl` for surfaces, and `rounded-full` only
for chips or circular controls. Writing lists and editorial photographs do not
need card surfaces, rounded frames, or shadows.

## Images

Choose each image for what it shows. A cover can be a photograph from the post,
a screenshot or diagram of the thing being explained, or an illustration when
the subject has nothing to photograph. Illustration is one option rather than a
house style: avoid repeating one style, palette, or depiction of Alex across
neighboring posts, and prefer a post's own photographs for trips and personal
notes. A post can go without a cover when nothing useful fits.

Covers are cropped twice: to a 16:9 frame at the top of the article and to a 3:2
thumbnail in post lists. Make new covers 16:9, at least 1600 pixels wide, and
keep the subject away from the left and right edges, which the thumbnail trims.
Existing covers can stay as they are.

Photographs should show their subject clearly at display size. Prefer a frame
that shows the place or object over one dominated by blur, shadow, or haze.

## Motion

Motion should clarify entry or interaction without asking for attention:

- Use `150ms` for simple field-border and feedback fades, `160ms` for small
  revealed items, and `200ms` for controls, navigation, cards, arrows, and
  disclosure indicators.
- Use the shared `ease-expo-out` curve (`cubic-bezier(0.16, 1, 0.3, 1)`) for
  spatial and interactive motion. Homepage content renders immediately without
  entry animations.
- Newly revealed topic links may use the short `topic-enter` fade and rise,
  staggered by no more than `20ms` per item.
- Blog posts may show a two-pixel reading-progress line from the title through
  the final prose paragraph. It should not include tags, subscription, or
  related-post content, and it should remain hidden when the article is too
  short to produce useful progress.
- State feedback may animate within a stable control label, such as the drawn
  check in the copy-email action. Feedback must not resize the control.
- Arrow links translate a few pixels on both hover and keyboard focus. Cards
  and other composite interactions should provide the same visual hierarchy for
  `focus-visible`/`focus-within` that they provide on hover.
- Animate the property that changes (`translate`, `rotate`, opacity, or color)
  instead of relying on a generic `transform` transition.
- Avoid looping, parallax, or layout-shifting animation.

The global reduced-motion rule removes nonessential animation and smooth
scrolling. It sets both animation and transition durations **and delays** to
zero so delayed content never remains hidden, and limits animation iteration to
one. New motion must work with `prefers-reduced-motion` and must not be required
to understand state.

## Responsive Behavior

Tailwind's default breakpoints are in use. Mobile is the baseline; `md`
(`768px`) is the main multi-column transition.

- Home, Writing, Now, and Contact stay visible at every width. The domain and
  navigation wrap onto two rows only when the available width requires it.
- The homepage columns collapse into a readable single-column flow on smaller
  screens. The compact reading line stays beneath the introduction at every
  width.
- Topic rows pair a small thumbnail with the title and date; excerpts occupy the
  full row on mobile. Related writing stays in one column at every width.
- Mobile controls and links should provide a 44px target. Compact chips may
  reduce their minimum height only at `md` and above.
- Verify copy wrapping, overflow, and visual balance at both mobile and desktop
  widths whenever typography or breakpoint-sensitive layout changes.

## Accessibility

- Keep one visible `h1` per route and preserve a logical heading order.
- Keep the skip link's `#main-content` target intact when changing the root
  layout.
- Use `aria-current` for active navigation. Writing remains active on individual
  posts and topic archives. Navigation links remain in the normal tab order on
  mobile and desktop.
- Keyboard focus must remain clearly visible with the accent ring and the
  appropriate `paper` or `surface` offset. If hover changes elevation, color,
  an image, or an arrow, provide an equivalent focus state without layout
  shift.
- Icon-only controls need accessible labels; form fields need associated
  labels; meaningful images need specific alt text.
- Do not communicate state through color alone or hide essential information
  behind hover.
- Avoid horizontal scrolling at common mobile widths.

## Route And Asset Boundaries

The standard homepage links directly to browser tools. Applications opens
them in windows. Keep tools usable in both contexts, including when the
window is narrower than the browser. Use the tool preview as its share image.
Preserve the [redirects for retired URLs](architecture-seo-status.md#routes-and-search).

Follow the [image workflow](../README.md#image-variant-automation) for blog assets.
