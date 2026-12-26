---
title: "Load Flow and Mandelbrot in the Browser"
date: "2026-04-10"
updated: "2026-10-29"
excerpt: "I went back to two old interests. Drawing the power grid gave me more trouble than solving the equations, and zooming in on the Mandelbrot set took more precision."
coverImage: "/assets/blog/small-interactive-tools-with-a-coding-agent/cover.webp"
coverAlt: "Illustration of Alex using load-flow and Mandelbrot tools across three screens"
tags:
  - "AI"
  - "Reflection"
---

I felt like doing something nostalgic, so I revisited two old interests by building a [load-flow solver](/experimental/load-flow/) and a [Mandelbrot explorer](/experimental/mandelbrot/). A coding agent helped me get both interfaces started. I used the tools to check the models and see how far I could get with the calculations running entirely in the browser.

## Load flow in the browser

Earlier in my career, I was more drawn to electrical power engineering than to software. I was especially fascinated by power-system analysis tools like PSS/E. The core problem was interesting: solve for voltages, phase angles, and power flows in a nonlinear system. The real utility models I had seen were much larger than the IEEE reference cases I used, so I carried the impression that the solvers themselves were heavy, specialized systems.

The browser tool used a Newton–Raphson solver on reference networks ranging from 9 to 118 buses. I put the network, editable inputs, solver, and results in one place. I could change a bus input, run the calculation, and inspect the resulting voltages and branch flows without moving between a model and a separate output view. That made load flow easier to reason about than equations alone.

The reference cases converged quickly, but they were small next to the utility models I had seen in PSS/E, and I did not try anything that large in the browser.

The harder part for me was the single-line diagram. Its drag-and-drop behavior, automatic layout, and handling of overlapping lines all had problems. Those issues kept the interface from feeling finished even when a calculation converged.

## Mandelbrot and precision

The Mandelbrot explorer came from a master’s degree course, ECE 8893 at Georgia Tech. In the course version, we used CUDA with one thread per pixel and the GNU Multiple Precision Arithmetic Library (GMP) to draw the set. I still like zooming into its edges, where each level reveals patterns that are related but not identical.

The first browser version was simpler, but it still had to do a lot of work per pixel. The further I zoomed in, the more digits I needed to tell nearby points apart. Ordinary JavaScript numbers weren’t precise enough for the viewport coordinates, so I used arbitrary-precision decimals.

I rendered asynchronously and used lower resolutions to keep the explorer responsive. I also limited the resolution at deep zooms and capped the iteration setting at 4,000. I don’t remember needing either limit in my C++ version with GMP. The browser version was slower than the CUDA one, but it was fast enough for me to keep exploring the edges.
