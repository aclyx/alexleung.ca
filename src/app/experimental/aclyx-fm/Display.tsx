import s from "./radio.module.css";

// Segments run clockwise from the top, with g across the middle.
const digits = [
  "abcdef",
  "bc",
  "abdeg",
  "abcdg",
  "bcfg",
  "acdfg",
  "acdefg",
  "abc",
  "abcdefg",
  "abcdfg",
];
const horizontal = "M4.5 4 8 .5H31L34.5 4 31 7.5H8Z";
const vertical = "M4 5 7.5 8.5V29L4 32.5.5 29V8.5Z";
const segments: [string, number, number, string][] = [
  ["a", 0, 0, horizontal],
  ["b", 31, 0, vertical],
  ["c", 31, 30, vertical],
  ["d", 0, 60, horizontal],
  ["e", 0, 30, vertical],
  ["f", 0, 0, vertical],
  ["g", 0, 30, horizontal],
];

export function Display({ frequency }: { frequency: number }) {
  const whole = Math.floor(frequency / 10).toString();
  const dot = whole.length * 45;
  return (
    <div className={s.readout} aria-hidden="true">
      <svg
        className={s.freq}
        viewBox={`0 0 ${dot + 53} 68`}
        preserveAspectRatio="xMinYMid meet"
      >
        <rect x={dot} y="60" width="8" height="8" rx="1" />
        {[...whole, String(frequency % 10)].map((digit, i) => (
          <g
            key={i}
            transform={`translate(${i * 45 + (i === whole.length ? 14 : 0)} 0)`}
          >
            {segments.map(([key, x, y, path]) => (
              <path
                key={key}
                d={path}
                transform={`translate(${x} ${y})`}
                opacity={digits[Number(digit)].includes(key) ? 1 : 0.052}
              />
            ))}
          </g>
        ))}
      </svg>
      <span>MHz</span>
      <div className={s.meter}>
        {[11, 22, 33, 40, 25, 16, 22, 35, 20, 28, 11, 17].map((height, i) => (
          <i
            key={i}
            style={{
              height,
              animationDuration: 422 + i * 49 + "ms",
              animationDelay: -246 * i + "ms",
            }}
          />
        ))}
      </div>
    </div>
  );
}
