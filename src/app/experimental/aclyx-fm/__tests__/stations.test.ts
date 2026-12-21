import { existsSync } from "node:fs";

import { nearestStation, nowPlaying, stations } from "../stations";

test("the dial snaps to the nearest preset across the FM band", () => {
  expect(
    [880, 891, 918, 919, 945, 997, 1053, 1080].map(nearestStation)
  ).toEqual([0, 0, 0, 1, 1, 2, 3, 3]);
});

test.each(stations)(
  "$name changes tracks on the broadcast clock and wraps",
  ({ tracks }) => {
    const cycle = tracks.reduce((total, track) => total + track.durationMs, 0);
    let start = cycle * 5_000_000;
    for (const [index, track] of tracks.entries()) {
      expect(nowPlaying(tracks, start)).toEqual({ index, offsetMs: 0 });
      start += track.durationMs;
      expect(nowPlaying(tracks, start - 1)).toEqual({
        index,
        offsetMs: track.durationMs - 1,
      });
    }
    expect(nowPlaying(tracks, start)).toEqual({ index: 0, offsetMs: 0 });
  }
);

test.each(stations)("$name has local audio and station artwork", (station) => {
  expect(
    existsSync("public/assets/aclyx-fm/" + station.artwork + ".webp")
  ).toBe(true);
  for (const track of station.tracks)
    expect(existsSync("public" + track.audio)).toBe(true);
});
