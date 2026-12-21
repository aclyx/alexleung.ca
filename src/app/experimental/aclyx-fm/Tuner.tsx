import { useRef, type KeyboardEvent } from "react";

import s from "./radio.module.css";
import { nearestStation, stations } from "./stations";

function position(frequency: number) {
  return (frequency - 880) / 2 + "%";
}

const ticks = Array.from({ length: 101 }, (_, i) => (
  <i
    key={i}
    className={[
      s.tick,
      i % 10 === 0 ? s.major : i % 5 === 0 ? s.medium : "",
    ].join(" ")}
    style={{ left: i + "%" }}
  >
    {i % 10 === 0 && <span>{88 + i / 5}</span>}
  </i>
));

type Props = {
  frequency: number;
  station: number;
  preview: (value: number) => void;
  select: (index: number) => void;
};

export function Tuner({ frequency, station, preview, select }: Props) {
  const start = useRef<{ x: number; y: number; frequency: number } | null>(
    null
  );
  const moved = useRef(false);

  function keys(event: KeyboardEvent) {
    switch (event.key) {
      case "ArrowLeft":
      case "ArrowDown":
      case "PageDown":
        select(station - 1);
        break;
      case "ArrowRight":
      case "ArrowUp":
      case "PageUp":
        select(station + 1);
        break;
      case "Home":
        select(0);
        break;
      case "End":
        select(stations.length - 1);
        break;
      default:
        return;
    }
    event.preventDefault();
  }

  return (
    <div className={s.tuning}>
      <div className={s.dial}>
        <div className={s.scale} aria-hidden="true">
          <div className={s.marks}>{ticks}</div>
          {stations.map(({ frequency }) => (
            <span
              key={frequency}
              className={s.pip}
              style={{ left: position(frequency) }}
            />
          ))}
          <div className={s.needle} style={{ left: position(frequency) }} />
        </div>
        <input
          type="range"
          aria-label="Tune frequency"
          className={s.tuner}
          min={880}
          max={1080}
          value={frequency}
          aria-valuetext={
            (frequency / 10).toFixed(1) +
            " MHz, " +
            stations[nearestStation(frequency)].name
          }
          onKeyDown={keys}
          onChange={(e) => preview(e.target.valueAsNumber)}
          onPointerUp={(e) =>
            select(nearestStation(e.currentTarget.valueAsNumber))
          }
          onPointerCancel={() => select(station)}
          onBlur={() => select(nearestStation(frequency))}
        />
      </div>
      <button
        className={s.knob}
        title="Drag to tune or click for the next station"
        aria-label="Tuning knob"
        onKeyDown={keys}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          start.current = { x: e.clientX, y: e.clientY, frequency };
          moved.current = false;
        }}
        onPointerMove={(e) => {
          if (!start.current) return;
          const delta =
            e.clientX - start.current.x + start.current.y - e.clientY;
          if (!moved.current && Math.abs(delta) < 5) return;
          moved.current = true;
          preview(
            Math.max(
              880,
              Math.min(1080, Math.round(start.current.frequency + delta * 1.25))
            )
          );
        }}
        onPointerUp={() => {
          if (moved.current) select(nearestStation(frequency));
          start.current = null;
        }}
        onPointerCancel={() => {
          start.current = null;
          select(station);
        }}
        onClick={(e) => {
          if (!moved.current || !e.detail) select(station + 1);
        }}
      >
        <span className={s.rim}>
          <span className={s.face}>
            <i
              style={{
                transform:
                  "rotate(" + (-150 + (frequency - 880) * 1.5) + "deg)",
              }}
            />
          </span>
        </span>
      </button>
    </div>
  );
}
