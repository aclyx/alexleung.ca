---
title: "A Desktop for My Website"
date: "2026-12-15"
excerpt: "I turned my blog into a folder and put my tools and games in resizable windows. The links to those programs in my old posts still work."
coverImage: "/assets/blog/a-desktop-for-my-website/cover.webp"
coverAlt: "Two windows on Alex’s Desktop, with a blog post about power flow on the left and an interactive model of a power grid on the right."
tags:
  - "Next.js"
draft: true
---

I rebuilt my website as a desktop modeled on the early Macintosh. My blog posts are files in a folder called [Writing](/blog/). The tools and games I’ve written are in [Applications](/#tools). You can open several windows in one browser tab, drag them around, resize them, and close them.

I often write about the programs I build. On the old site, clicking a link to try one took you away from the paragraph explaining how it worked. Now you can leave the explanation open beside the program.

I wanted that to work with the links already in my posts. I also wanted to keep adding to the site without writing a desktop version of every new post and program.

## I kept the pages behind the old links

Earlier this year I wrote about [how this blog works](/blog/boring-blog-architecture/). I used the post itself as an example. Next.js takes the Markdown I wrote and produces `out/blog/boring-blog-architecture/index.html`. That part of the explanation still holds.

GitHub Pages serves the HTML at `/blog/boring-blog-architecture/`. Anyone who bookmarked the post can start there without ever visiting the home page. That’s why I put the code that starts the desktop in the layout shared by every page.

![Next.js builds the site from shared sources. GitHub Pages serves the HTML, and the browser either keeps the standard page or opens Alex’s Desktop.](/assets/blog/a-desktop-for-my-website/one-site-two-views.webp)

When you follow that bookmark, a React component called `SiteView` looks up the URL and opens the article in a desktop window. With JavaScript off, the article is already there to read. You can also [read it in the original layout](/blog/boring-blog-architecture/?view=page) by adding `?view=page` to the address.

## The blog index became a folder

To look up a URL, the desktop needs a list of the things it can open. I already had a list of posts for the blog index, so I used it to build the first part of that catalog. The title becomes the file name in Writing, and the excerpt becomes the preview you see when you select it.

A file in Writing is an ordinary link. If you copy the link to my post about the blog, you get the same `/blog/boring-blog-architecture/` address. Double-click the file and the desktop opens a reader window. If you came in through your bookmark and already have that post open, the desktop brings it to the front.

I left the articles themselves out of the catalog. Otherwise, you’d have to download my entire blog just to browse the titles. When Next.js builds a post, it also saves the article’s HTML in a file called `document.json` alongside `index.html`.

When you open a post from Writing, the reader fetches `document.json` and displays the article in a window. It makes the same request when you arrive through a bookmark. In that case, the browser gets the text twice because GitHub Pages already sent it in `index.html`.

## Old links now open apps in windows

I built a simulator that calculates how much power flows through each line in an electrical grid. My [article about power flow](/blog/ac-load-flow-newton-raphson/) explains the equations it solves. On a computer, you can [open the article and simulator side by side](/blog/ac-load-flow-newton-raphson/?with=load-flow) and change the demand for electricity in one window while you read in the other.

The link to [Load Flow Analysis](/experimental/load-flow/) in that article still points to `/experimental/load-flow/`. Once I added the simulator to the catalog, the desktop could recognize that address and open the simulator in a window. You can still Command-click or Ctrl-click the link to open it in a new tab.

One React component, `Window`, handles moving, resizing, and closing. I use it around a file list for folders and around the reader for articles. For a program, I put an iframe inside `Window` and load the program’s original web page in it.

![The desktop keeps an ordered list of open windows and saves their layout in the browser. Finder, Reader, and Application share the same window controls.](/assets/blog/a-desktop-for-my-website/desktop-runtime.webp)

The simulator sees the width of the frame as the width of its browser. When I drag a corner to make the window narrower, it switches to the layout I built for a phone.

The simulator also has a link back to the equations in my power grid article. Following that link inside the frame would leave you with two copies of the article and no simulator. So when you click the link, the frame sends the URL to the desktop. The desktop finds the open article by its URL and brings it to the front.

## How I kept the Back button working

Suppose you open my power grid article from Writing and follow the link to the simulator. You can now copy the simulator’s URL from the address bar. The desktop uses `history.pushState()` to add that URL to the tab’s history without reloading the page.

![Following the link in the article adds the simulator URL to browser history. The article is the previous entry and the simulator is the current one.](/assets/blog/a-desktop-for-my-website/links-and-history.webp)

When you press Back, the browser restores the article’s URL and sends a `popstate` event. The desktop looks up that URL and brings the article to the front, still scrolled to the paragraph you were reading. Press Forward and the simulator comes back with the demand slider where you left it.

Keeping the slider in place depends on how I bring a window to the front. Moving an iframe to the end of the document can reload the page inside it and reset the simulator. I leave each window where it is in the document and change its CSS `z-index` to control which one appears on top.

I save the URL you came from with each new history entry. When you close the simulator, the desktop checks whether the window underneath matches that URL. If it does, the desktop goes back to the article’s existing entry. That keeps the article from appearing twice in a row, so pressing Back once takes you to Writing.

## I can reorganize the desktop without changing URLs

Next.js still uses the directories under `src/app` to match each URL to a page and its layouts. The page for my puzzle game [Patch Bay](/experimental/patch-bay/) is in `src/app/experimental/patch-bay/`, which gives it the address `/experimental/patch-bay/`.

If the desktop mirrored those directories, you’d find the game in a folder called `experimental`. I wanted it in Applications. Moving the page to a new directory would have changed the game’s URL and broken the link in [my article about building it](/blog/chips-challenge-engine-in-the-browser/).

I let the catalog decide what goes in each folder. To put Patch Bay in Applications, I added one entry to the list of games.

```ts
{ id: "patch-bay", name: "Patch Bay", icon: "robot" }
```

The desktop and the sitemap both get `/experimental/patch-bay/` from the game’s ID. A bookmark to that address still opens the game in a full tab. The same link in my article opens it in a desktop window.

I didn’t have to register the article you’re reading anywhere. It appears in [Writing](/blog/) automatically, and I tagged it `Next.js`, so it also appears in the [Next.js folder](/blog/tags/next-js/). Both folders list the same file. Open it from either one and you’ll come back to this window.
