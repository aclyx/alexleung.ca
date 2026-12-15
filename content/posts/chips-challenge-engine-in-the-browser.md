---
title: "Bringing Chip’s Challenge to the Browser With Tile World"
date: "2026-12-02"
updated: "2026-12-15"
excerpt: "Tile World already had the Windows rules in C. I used WebAssembly to run them in Patch Bay, then built the art and touch controls around the original puzzles."
coverImage: "/assets/blog/chips-challenge-engine-in-the-browser/cover.webp"
coverAlt: "Two views of Chiller. Chip stays put while a pink ball rolls onto a green switch and the wall at lower left opens."
tags:
  - "WebAssembly"
draft: false
---

Lately I’ve seen people using coding models to recreate games, including a [Call of Duty–style shooter](https://x.com/mattshumer_/status/2081054356405731740) and a [multiplayer version of Minecraft embedded in an X post](https://x.com/jaivin/status/2107558218629288035). Those projects inspired me to revisit _Chip’s Challenge_, a Windows game I played when I was a child.

The player guides Chip through a maze one square at a time. In a typical level, an empty chip socket blocks the way to the exit. Chip can open it only after collecting enough microchips.

I wanted to play all 149 puzzles in a browser, with arrow keys on a computer or touch controls on a phone. I called the port [Patch Bay](/experimental/patch-bay/) (a patch bay is a panel for routing signals, and over half the puzzles have water in them).

## Keeping Tile World’s Windows engine

The Windows game stores the starting layout of each puzzle in [`CHIPS.DAT`](https://www.seasip.info/ccfile.html). My first plan was to write a TypeScript engine that would read that file, then advance the board in steps called ticks. The timing matters even while Chip stands still. Without any input, a ball can roll onto a switch and open a wall across the room. Moving the ball one tick late could leave the wall closed when Chip reaches it.

I found an open-source recreation of _Chip’s Challenge_ called Tile World 2. At first I was going to use its [Windows engine](https://github.com/SicklySilverMoon/tworld/blob/df08b921ec718884c141020c6feaf0c0e45f8e8a/mslogic.c) as a reference. For the ball and switch alone, I’d have to read the C code to see whether the switch takes effect before Chip moves, reproduce that order in TypeScript, and check that the two engines agreed.

I could run the reference implementation itself in the browser. I decided to drop the TypeScript rewrite and compile Tile World’s C engine to WebAssembly, a binary format the browser can run alongside JavaScript. That left me free to work on the controls, sound, and artwork.

[![The game loop starts with the level’s board. Each tick reads a direction or no input, runs the Windows rules, and reports the updated board and sound cues. If play continues, the updated state feeds the next tick. A win or loss ends the loop.](/assets/blog/chips-challenge-engine-in-the-browser/tick.webp)](/assets/patch-bay/windows-rules.html)

[Explore the individual Windows rules](/assets/patch-bay/windows-rules.html)

## Calling the C engine from TypeScript

I wrote a small C adapter so the browser could start a level, advance the simulation one tick, and inspect a square on the board. My [build script](https://github.com/aclyx/alexleung.ca/blob/main/scripts/patch-bay/build-engine.sh) uses Clang to compile that adapter along with Tile World’s rules, level decoder, and random number generator. The resulting module, `ms-engine.wasm`, is under 38 KB.

![At build time Clang compiles Tile World’s C rules with Patch Bay’s adapter and sound patch. In the browser, JavaScript loads the level from CHIPS.DAT and sends commands to the WebAssembly module. It reads back the board, sound flags, and outcome.](/assets/blog/chips-challenge-engine-in-the-browser/engine.webp)

In the browser, Patch Bay downloads the module and [instantiates it](https://github.com/aclyx/alexleung.ca/blob/main/src/app/experimental/patch-bay/engine.ts).

```typescript
const { instance } = await WebAssembly.instantiate(
  await response.arrayBuffer()
);
```

Patch Bay uses `instance.exports` as its engine object. That gives JavaScript the adapter’s functions and access to the module’s memory.

The original puzzles arrive separately. On a first visit, [Patch Bay fetches `CHIPS.DAT` from GitHub](https://github.com/aclyx/alexleung.ca/blob/main/src/app/experimental/patch-bay/PatchBay.tsx), checks its hash, and saves a copy in local storage when available. On return visits it checks the saved copy’s hash again before using it. To start a level, JavaScript copies that level’s record into the module’s memory and calls `start`.

The arrow keys and the phone’s D-pad feed the same [TypeScript game loop](https://github.com/aclyx/alexleung.ca/blob/main/src/app/experimental/patch-bay/console.ts). A tap on the D-pad requests one step, and holding an arrow repeats it. Each tick, the loop passes a direction to request a move or zero for no input.

```typescript
const outcome = this.engine.step(command);
```

The [C adapter](https://github.com/aclyx/alexleung.ca/blob/main/scripts/patch-bay/bridge.c) advances Tile World’s simulation either way. The return value is zero while play continues, positive for a win, and negative for a loss. The board stays in the module’s memory. To draw a square, the browser reads its upper and lower tile IDs from the adapter. A ball can occupy the upper layer while a switch sits underneath.

I used [recorded solutions from other players](https://davidstolp.com/old/chips/tws/?set=CHIPS) to check whether the browser delivered each move on time. On level 23, Blobnet, a square that was safe in the recording could have a blob on it in the replay.

On each turn, a blob tries directions in random order and takes the first one it can. The recording includes the random seed the engine uses to reproduce that order. It also includes the starting phase, which determines whether the blobs get their first turn on tick four or tick eight. After that, they get a turn every eight ticks.

I bypassed the browser controls and fed the moves directly to the engine on the recorded ticks. I tried eight different seeds with both starting phases on each level. On 35 levels, at least one replay failed to reach the exit. On Blobnet, Chip lost [all 16 times](https://github.com/aclyx/alexleung.ca/blob/main/docs/patch-bay-verification.md#finish-ticks-by-board) even though every move arrived on time.

To isolate the effect of the controls, I restored each recording’s seed and starting phase and replayed it once through the keyboard and once through an emulated touch D-pad. On Blobnet, Chip reached the exit on tick 1,292 both times, exactly as in the recording. [The finish ticks matched on all 149 levels](https://github.com/aclyx/alexleung.ca/blob/main/docs/patch-bay-verification.md).

## Playing Tile World’s sound cues in the browser

Tile World already signaled events such as collecting a microchip or opening a door. Each event set a bit in a sound-effects field. After a tick, Patch Bay reads those bits and [synthesizes the corresponding sounds with Web Audio](https://github.com/aclyx/alexleung.ca/blob/main/src/app/experimental/patch-bay/audio.ts).

A green switch could open a wall in silence. Playing a click when Chip stepped on the switch would have missed the ball rolling over it. I wanted to hear the click whenever the wall moved, so I added the cue where Tile World changes the walls, inside `togglewalls()`.

```c
addsoundeffect(SND_WALL_TOGGLE);
```

The [patch](https://github.com/aclyx/alexleung.ca/blob/main/scripts/patch-bay/ms-audio.patch) also adds a cue for stepping onto a hint tile and sets existing flags for actions such as pushing a block. When a block lands on a green switch, both the shove and the click can sound on the same tick.

## Drawing Patch Bay as an electronics workbench

The original game had already turned computer hardware into puzzle pieces. I asked Codex for mockups of a few visual themes and picked the electronics workbench to keep that character. Patch Bay has an ivory case around a dark green display, like a piece of bench equipment.

Each tile ID from the engine maps to a drawing on one custom sprite sheet. The renderer [makes and caches alternate poses](https://github.com/aclyx/alexleung.ca/blob/main/src/app/experimental/patch-bay/spriteMotion.ts) from those drawings. To depress a switch, it lowers the cap and leaves the base in place. It draws that pose for as long as a piece covers the switch.

In the clip from Chiller, level 110, Chip stays on his starting square. Two rows below him, a pink ball rolls onto the green switch. With the sound on, the click marks the instant the wall at the lower left opens.

[![Play seven seconds of Chiller with sound. The ball repeatedly presses the switch, opening and closing the wall while Chip stands still.](/assets/blog/chips-challenge-engine-in-the-browser/chiller-poster.webp)](/assets/video/patch-bay-chiller.mp4)
