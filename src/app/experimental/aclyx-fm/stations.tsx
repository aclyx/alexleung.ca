import type { ReactNode } from "react";

type Track = {
  title: string;
  source: string;
  audio: string;
  durationMs: number;
};

type Station = {
  name: string;
  frequency: number; // Tenths of a MHz, matching the tuner step.
  artwork: string;
  alt: string;
  notes: ReactNode;
  tracks: Track[];
};

export const stations: Station[] = [
  {
    name: "Rain",
    frequency: 891,
    artwork: "teahouse",
    alt: "A black cat watches the rain from a teahouse window.",
    notes:
      "Listen for the clink of a teacup between showers. Even the sound of tea pouring into the cup is synthesized.",
    tracks: [
      {
        title: "Rain on the Roof",
        source: "Raindrops and teacups",
        audio: "/assets/aclyx-fm/rooftops.mp3",
        durationMs: 108_000,
      },
      {
        title: "Passing Storm",
        source: "Distant thunder",
        audio: "/assets/aclyx-fm/storm.mp3",
        durationMs: 112_000,
      },
      {
        title: "Window Seat",
        source: "Rain and soft piano",
        audio: "/assets/aclyx-fm/window.mp3",
        durationMs: 104_000,
      },
    ],
  },
  {
    name: "Nature",
    frequency: 945,
    artwork: "lake",
    alt: "A tent among the pines on the shore of an alpine lake.",
    notes: (
      <>
        I remember how loud the wind was when we{" "}
        <a href="/blog/two-nights-in-desolation-wilderness/">
          camped by a lake
        </a>
        . On this station, the wind dies down and the crickets take over.
      </>
    ),
    tracks: [
      {
        title: "By the Water",
        source: "Waves and wind",
        audio: "/assets/aclyx-fm/water.mp3",
        durationMs: 110_000,
      },
      {
        title: "First Light",
        source: "Birdsong and a creek",
        audio: "/assets/aclyx-fm/first-light.mp3",
        durationMs: 108_000,
      },
      {
        title: "Nightfall",
        source: "Crickets and owls",
        audio: "/assets/aclyx-fm/nightfall.mp3",
        durationMs: 114_000,
      },
    ],
  },
  {
    name: "Beats",
    frequency: 997,
    artwork: "watch",
    alt: "An open mechanical wristwatch on a watchmaker’s bench.",
    notes:
      "In Clockwork, a simulated watch ticks eight times a second. At 80 beats a minute, that works out to six ticks per beat.",
    tracks: [
      {
        title: "Clockwork",
        source: "Lo-fi · 80 BPM",
        audio: "/assets/aclyx-fm/clockwork.mp3",
        durationMs: 99_000,
      },
      {
        title: "Side Streets",
        source: "Bossa nova · 96 BPM",
        audio: "/assets/aclyx-fm/side-streets.mp3",
        durationMs: 103_000,
      },
      {
        title: "Half Asleep",
        source: "Downtempo · 72 BPM",
        audio: "/assets/aclyx-fm/half-asleep.mp3",
        durationMs: 110_000,
      },
    ],
  },
  {
    name: "Arcade",
    frequency: 1053,
    artwork: "arcade",
    alt: "A train pulls into a station at dusk beside a waiting cat.",
    notes: (
      <>
        Night Service is from <a href="/experimental/last-local/">Last Local</a>
        . Relay Logic is from <a href="/experimental/patch-bay/">Patch Bay</a>.
        Extra Life and Save Point were written for the radio.
      </>
    ),
    tracks: [
      {
        title: "Night Service",
        source: "Game music · Last Local",
        audio: "/assets/kickturn/last-local-night-service.mp3",
        durationMs: 87_273,
      },
      {
        title: "Relay Logic",
        source: "Game music · Patch Bay",
        audio: "/assets/aclyx-fm/relay.mp3",
        durationMs: 60_000,
      },
      {
        title: "Extra Life",
        source: "Chiptune · 120 BPM",
        audio: "/assets/aclyx-fm/extra-life.mp3",
        durationMs: 99_000,
      },
      {
        title: "Save Point",
        source: "Synths · 90 BPM",
        audio: "/assets/aclyx-fm/save-point.mp3",
        durationMs: 110_000,
      },
    ],
  },
];

export function nearestStation(frequency: number) {
  return stations.reduce(
    (best, station, index) =>
      Math.abs(station.frequency - frequency) <
      Math.abs(stations[best].frequency - frequency)
        ? index
        : best,
    0
  );
}

// All listeners join the same point in the rotation without a streaming server.
export function nowPlaying(tracks: Track[], time: number) {
  const cycle = tracks.reduce((ms, track) => ms + track.durationMs, 0);
  let offsetMs = time % cycle;
  let index = 0;
  while (offsetMs >= tracks[index].durationMs) {
    offsetMs -= tracks[index].durationMs;
    index++;
  }
  return { index, offsetMs };
}
