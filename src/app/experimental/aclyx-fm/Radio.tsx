"use client";

import { useEffect, useRef, useState, type CSSProperties } from "react";

import { Display } from "./Display";
import s from "./radio.module.css";
import { nowPlaying, stations } from "./stations";
import { Tuner } from "./Tuner";

const number = (i: number) => String(i + 1).padStart(2, "0");

export function Radio() {
  const player = useRef<HTMLAudioElement>(null);
  const noise = useRef<HTMLAudioElement>(null);
  const info = useRef<HTMLButtonElement>(null);
  const [selected, setSelected] = useState(0);
  const [trackIndex, setTrackIndex] = useState(0);
  const [preview, setPreview] = useState<number>();
  const [playing, setPlaying] = useState(false);
  const [failed, setFailed] = useState(false);
  const [notes, setNotes] = useState(false);
  const [level, setLevel] = useState(65);
  const [muted, setMuted] = useState(false);
  const station = stations[selected];
  const nextTrack = (trackIndex + 1) % station.tracks.length;
  const track = station.tracks[trackIndex];
  const volume = muted ? 0 : level;
  const tuning = preview !== undefined;
  const sliderStyle: CSSProperties & { "--vol": string } = {
    "--vol": volume + "%",
  };

  useEffect(() => {
    const audio = player.current!;
    const hiss = noise.current!;
    return () => {
      audio.pause();
      hiss.pause();
    };
  }, []);

  useEffect(() => {
    const audio = player.current!;
    const hiss = noise.current!;
    audio.volume = volume / 100;
    audio.muted = !volume || tuning;
    hiss.volume = volume / 100;
    if (tuning && playing && volume) void hiss.play().catch(() => {});
    else hiss.pause();
  }, [playing, tuning, volume]);

  // Keep the standby display on the broadcast clock without loading any audio.
  useEffect(() => {
    if (playing || failed) return;
    let timer: number;
    function refresh() {
      const { index, offsetMs } = nowPlaying(station.tracks, Date.now());
      setTrackIndex(index);
      timer = window.setTimeout(
        refresh,
        station.tracks[index].durationMs - offsetMs
      );
    }
    refresh();
    return () => window.clearTimeout(timer);
  }, [station, playing, failed]);

  function tune(index: number, play: boolean, requested?: number) {
    const audio = player.current!;
    const tracks = stations[index].tracks;
    const slot =
      requested === undefined
        ? nowPlaying(tracks, Date.now())
        : { index: requested, offsetMs: 0 };
    setSelected(index);
    setTrackIndex(slot.index);
    setFailed(false);
    if (!play) return;
    const src = tracks[slot.index].audio;
    if (audio.getAttribute("src") !== src || audio.error) audio.src = src;
    audio.currentTime = slot.offsetMs / 1000;
    setPlaying(true);
    void audio.play().catch((error) => {
      // A new selection or a quick pause cancels the previous play request.
      if (error.name === "AbortError") return;
      setPlaying(false);
      setFailed(true);
    });
  }

  function select(index: number) {
    setPreview(undefined);
    const next = (index + stations.length) % stations.length;
    if (next !== selected) tune(next, playing);
  }
  function toggleNotes(open: boolean) {
    setNotes(open);
    if (!open) info.current?.focus({ preventScroll: true });
  }

  return (
    <div
      className={s.housing + (playing ? " " + s.playing : "")}
      onKeyDown={(e) => {
        if (e.key === "Escape" && notes) toggleNotes(false);
      }}
    >
      <audio
        ref={player}
        preload="none"
        onPause={(e) => {
          if (e.currentTarget.paused && !e.currentTarget.ended)
            setPlaying(false);
        }}
        onEnded={() => tune(selected, true, nextTrack)}
        onError={() => {
          setPlaying(false);
          setFailed(true);
        }}
      />
      <audio
        ref={noise}
        src="/assets/aclyx-fm/tuning.mp3"
        preload="none"
        loop
      />
      <div className={s.radio}>
        <div className={s.brandbar}>
          <h1>
            <svg viewBox="0 0 42 26" aria-hidden="true">
              <path d="M0 23 10 3h8L8 23zm12 0L22 3h8L20 23zm12 0L34 3h8L32 23z" />
            </svg>
            aclyx <em>FM</em>
          </h1>
          <div className={s.grille} />
          <div className={s.status}>
            <i />
            {playing ? "ON AIR" : "STANDBY"}
          </div>
        </div>
        <section className={s.glass} aria-label="Station display">
          <div
            className={s.scene}
            role="img"
            aria-label={station.alt}
            style={{
              backgroundImage: `url(/assets/aclyx-fm/${station.artwork}.webp)`,
            }}
          />
          <div className={s.lcd} aria-hidden={notes}>
            <div className={s.station}>
              <span>
                {number(selected)} / {station.name.toUpperCase()}
              </span>
              <svg className={s.signal} viewBox="0 0 27 17" aria-hidden="true">
                <path d="M1 16v-3h3v3zm5 0v-6h3v6zm5 0V7h3v9zm5 0V4h3v12zm5 0V1h3v15z" />
              </svg>
            </div>
            <Display frequency={preview ?? station.frequency} />
            <div className={s.program} aria-live="polite" aria-atomic="true">
              <span className="sr-only">
                {station.name}, {station.frequency / 10} MHz.{" "}
              </span>
              <div className={s.track}>{track.title}</div>
              <span className={s.origin}>
                {failed
                  ? "Audio unavailable. Press play to retry."
                  : track.source}
              </span>
            </div>
          </div>
          {notes && (
            <article className={s.notes}>
              <div className={s.noteheading}>
                STATION NOTES
                <button
                  autoFocus
                  className={s.done}
                  onClick={() => toggleNotes(false)}
                >
                  Done
                </button>
              </div>
              <h2>{track.title}</h2>
              <p>{station.notes}</p>
              <button
                className={s.other}
                onClick={() => tune(selected, true, nextTrack)}
              >
                {playing ? "Switch to" : "Play"}{" "}
                {station.tracks[nextTrack].title} →
              </button>
            </article>
          )}
        </section>
        <Tuner
          frequency={preview ?? station.frequency}
          station={selected}
          preview={setPreview}
          select={select}
        />
        <div className={s.bank} role="group" aria-label="Presets">
          {stations.map(({ name, frequency }, i) => (
            <button
              key={name}
              aria-pressed={selected === i}
              aria-label={name + " " + frequency / 10 + " FM"}
              onClick={() => select(i)}
            >
              <i />
              <span className={s.keyid}>{number(i)}</span>
              <span className={s.name}>{name}</span>
            </button>
          ))}
        </div>
        <div className={s.controls}>
          <div className={s.transport}>
            <button
              aria-label="Previous station"
              onClick={() => select(selected - 1)}
            >
              <svg viewBox="0 0 24 24">
                <path d="M3 5h3v14H3zm4 7L20 4v16z" />
              </svg>
            </button>
            <button
              className={s.play}
              aria-label={playing ? "Pause" : "Play"}
              onClick={() => {
                if (playing) {
                  player.current?.pause();
                  setPlaying(false);
                } else tune(selected, true);
              }}
            >
              <svg viewBox="0 0 24 24">
                <path
                  d={playing ? "M5 4h5v16H5zm9 0h5v16h-5z" : "M6 3v18l15-9z"}
                />
              </svg>
            </button>
            <button
              aria-label="Next station"
              onClick={() => select(selected + 1)}
            >
              <svg viewBox="0 0 24 24">
                <path d="M21 5h-3v14h3zm-4 7L4 4v16z" />
              </svg>
            </button>
          </div>
          <div className={s.volume}>
            <button
              aria-label={volume ? "Mute" : "Unmute"}
              onClick={() => setMuted(!muted)}
            >
              <svg viewBox="0 0 24 24">
                <path d="M2 9h4l6-5v16l-6-5H2z" />
                <path
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  d={
                    volume ? "M15 8q4 4 0 8m3-11q7 7 0 14" : "m15 9 7 7m0-7-7 7"
                  }
                />
              </svg>
            </button>
            <input
              className={s.slider}
              type="range"
              aria-label="Volume"
              min="0"
              max="100"
              value={volume}
              style={sliderStyle}
              onChange={(e) => {
                const next = e.target.valueAsNumber;
                if (next) setLevel(next);
                setMuted(!next);
              }}
            />
          </div>
          <button
            className={s.info}
            ref={info}
            aria-expanded={notes}
            aria-label="Station notes"
            onClick={() => toggleNotes(!notes)}
          >
            <svg viewBox="0 0 20 20">
              <circle
                cx="10"
                cy="10"
                r="8"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.8"
              />
              <path d="M9 5h2v2H9zm-1 4h3v5h1v1H8v-1h1v-4H8z" />
            </svg>
            <span>
              <span>Station </span>notes
            </span>
          </button>
        </div>
      </div>
    </div>
  );
}
