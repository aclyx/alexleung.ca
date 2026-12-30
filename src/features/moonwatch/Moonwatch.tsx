"use client";

import { Fragment, useEffect, useId, useRef, useState } from "react";
import {
  FiActivity,
  FiArrowRight,
  FiBox,
  FiCheck,
  FiChevronDown,
  FiClock,
  FiInfo,
  FiLayers,
  FiLink,
  FiMaximize,
  FiMinimize,
  FiMinus,
  FiPause,
  FiPlay,
  FiPlus,
  FiRefreshCw,
  FiRotateCcw,
  FiSettings,
  FiSlash,
  FiSquare,
  FiWatch,
  FiX,
} from "react-icons/fi";

import Image from "next/image";

import {
  MOONWATCH_NOTES_PATH,
  MOONWATCH_PREVIEW,
  MOONWATCH_TITLE,
} from "@/constants/moonwatch";

import {
  advance,
  angles,
  balanceAngle,
  buttonTravel,
  calibre,
  clutchState,
  crownStage,
  diagramFace,
  dialReading,
  dialScale,
  energy,
  escapementPhase,
  frictionLeaf,
  frictionWindow,
  fullWind,
  fullyWound,
  gearOutline,
  hammerDiagram,
  handProfile,
  hook,
  hookRadius,
  hourLink,
  hourSwing,
  indicatedElapsed,
  initialClock,
  inspectBeat,
  inspectMinute,
  latch,
  lockHeel,
  lockHook,
  lockLeafPath,
  lockLink,
  lockPort,
  lockProfile,
  lockRamp,
  lockStuds,
  minuteInspection,
  minutesPerWind,
  motionWorks,
  pinionPhase,
  pivots,
  pose,
  primerClock,
  push,
  pusherSlope,
  reading,
  rearResetting,
  recorder,
  recorderMarks,
  registers,
  reserveSeconds,
  resetFace,
  resetStroke,
  returnPin,
  returnPinRadius,
  runDown,
  selectCrown,
  shoeArc,
  shoeRadius,
  slideContact,
  springProfile,
  springRadius,
  springSpec,
  takeUp,
  tau,
  transmitting,
  turnCrown,
  wind,
  type Clock,
  type LockPath,
  type Speed,
} from "./mechanism";
import s from "./moonwatch.module.css";
import { readView, viewQuery, viewUrl } from "./navigation";
import {
  caseGroups,
  crownStudy,
  cutaways,
  displayPreferences,
  driveNotes,
  explosion,
  gearNotes,
  handPaths,
  hourDriveView,
  initialView,
  isHand,
  parts,
  rateRows,
  regulatorView,
  runnerAngles,
  runnerStudy,
  sectionForPart,
  tracePath,
  trainRoute,
  type Fitting,
  type Hand,
  type Mode,
  type Part,
  type RunnerAngle,
  type Section,
  type View,
} from "./parts";
import type { mount } from "./viewer";

const runnerOrder: RunnerAngle[] = ["under", "lifted", "back"];
const caseViews: View["angle"][] = [
  "Straight",
  "Macro",
  "Oblique",
  "Left side",
  "Crown side",
];
type DisplayOption = keyof ReturnType<typeof displayPreferences>;
const displayOptions: [DisplayOption, string][] = [
  ["showCase", "Case"],
  ["frontGlass", "Front crystal"],
  ["rearGlass", "Rear crystal"],
];
const speeds: Speed[] = [0.1, 1, 60];
const beatSpeeds: Speed[] = [0.01, 0.1, 1];
const springTargets: Parameters<typeof inspectBeat>[1][] = [
  "Tight",
  "Center",
  "Open",
];
const beatTargets: Parameters<typeof inspectBeat>[1][] = [
  "Lock",
  "Unlock",
  "Direct",
  "Lever",
];
// The impulses alternate six times a second. Describe a single impulse only
// when the visitor has stopped the movement to inspect it.
function pausedBeat(clock: Clock, spring: boolean) {
  if (!clock.paused) return null;
  if (spring) {
    const angle = balanceAngle(clock.releases);
    const target =
      Math.abs(angle) < 0.01 ? "Center" : angle > 0 ? "Open" : "Tight";
    return { target, label: target };
  }
  const { direct, unlocking, locked } = escapementPhase(clock);
  const jewel = direct ? "entry" : "exit";
  if (unlocking)
    return {
      target: "Unlock",
      label: "Unlocking",
      text: `The balance pin turns the fork. As the ${jewel} jewel slides off the tooth, it nudges the wheel backward. The model estimates this movement from the shape of the jewel.`,
    };
  if (locked)
    return {
      target: "Lock",
      label: "Locked",
      text: `A long tooth rests against the ${jewel} jewel. The train waits here until the balance pin returns to the fork.`,
    };
  if (direct)
    return {
      target: "Direct",
      label: "Direct impulse",
      text: "In the watch, a long gold tooth pushes the jewel on the balance roller. The model leaves a small gap between them.",
    };
  return {
    target: "Lever",
    label: "Lever impulse",
    text: "The smaller star acts on the middle jewel, and the fork passes the impulse to the balance roller. The model leaves a small gap at the jewel.",
  };
}
function isSection(id: string): id is Section {
  return Object.hasOwn(cutaways, id);
}
function isPart(id: string): id is Part {
  return Object.hasOwn(parts, id);
}
function RateTable({
  path,
  timing = false,
  current,
  choose,
  noteForStep,
}: {
  path: { route: readonly string[]; wheels: readonly string[] };
  timing?: boolean;
  current?: number;
  choose?: (i: number) => void;
  noteForStep?: string;
}) {
  const tableId = useId();
  const rows = rateRows(path.wheels, timing);
  const table = (
    <table aria-label="Running gear rates">
      <thead>
        <tr>
          <th scope="col">Component</th>
          <th scope="col">Ratio</th>
          <th scope="col">One turn</th>
        </tr>
      </thead>
      <tbody>
        {path.route.map((name, i) => {
          // The spring stores energy but has no fixed rotation period.
          const rate = rows.find((row) => row.i === i);
          const target = tableId + "-" + i;
          const ratio = rate?.ratio ?? "Source";
          const period = (rate?.time ?? "—") + (rate?.indexed ? "*" : "");
          return (
            <Fragment key={path.wheels[i]}>
              <tr data-current={i === current}>
                <th scope="row">
                  {choose ? (
                    <button
                      id={target}
                      aria-describedby={
                        current === i ? target + "-note" : undefined
                      }
                      onClick={() => choose(i)}
                      aria-pressed={i === current}
                      aria-label={
                        i === path.route.length - 1 ? "Trace to " + name : name
                      }
                    >
                      {name}
                    </button>
                  ) : (
                    name
                  )}
                </th>
                <td>
                  {choose ? <label htmlFor={target}>{ratio}</label> : ratio}
                </td>
                <td>
                  {choose ? <label htmlFor={target}>{period}</label> : period}
                  {!choose && rate && <small>{rate.hz} Hz</small>}
                </td>
              </tr>
              {i === current && (
                <tr className={s.stepNote}>
                  <td colSpan={3} id={target + "-note"}>
                    {rate && <strong>{rate.hz} Hz </strong>}
                    {noteForStep}
                  </td>
                </tr>
              )}
            </Fragment>
          );
        })}
      </tbody>
    </table>
  );
  const note = (
    <p>
      Some tooth counts are estimates.
      {rows.some((r) => r.indexed) &&
        " * Average over a lap. The counter advances once per elapsed minute."}
    </p>
  );
  if (!choose)
    return (
      <details className={s.rates}>
        <summary>Gear ratios and rates</summary>
        {table}
        {note}
      </details>
    );
  return (
    <div className={s.rates} role="group" aria-label="Follow the drive">
      {table}
      {note}
    </div>
  );
}
const tabs: [Mode, typeof FiBox][] = [
  ["Explore", FiBox],
  ["Escapement", FiActivity],
  ["Hands", FiWatch],
  ["Crown", FiSettings],
  ["Chronograph", FiClock],
];
const callouts: Record<string, string> = {
  crown: "Crown",
  balanceStop: "Stop lever",
  heart: "Seconds",
  minuteHeart: "Minutes",
  hammer: "Hammer",
  hammerBolt: "Catch",
  slidingPinion: "Sliding pinion",
  ratchet: "Ratchet",
  windingWheel: "Crown wheel",
  settingGear: "Setting wheel",
  upperPusher: "Start / stop",
  lowerPusher: "Reset",
  bridge: "Bridges",
  plate: "Mainplate",
  barrel: "Barrel",
  coil: "Mainspring",
  hour: "Hour hand",
  minute: "Minute hand",
  sweep: "Chronograph seconds",
  center: "Center",
  third: "Third",
  fourth: "Fourth",
  balance: "Balance",
  escape: "Escape wheel",
  drive: "Drive",
  runner: "Runner",
  counter: "Counter",
  transfer: "Transfer",
  finger: "Finger",
  intermediate: "Intermediate",
  motion: "Motion works",
  hourRecorder: "Hour recorder",
  hourHammer: "Hour hammer",
  hourSlide: "Slide",
  hourLock: "Hour lock",
  fork: "Lever",
  roller: "Balance roller",
  coupling: "Coupling",
  cam: "Cam",
  switchTail: "Pivot",
  upperLever: "Lever",
  pawl: "Pawl",
  nose: "Contact",
  cannon: "Cannon pinion",
  hourWheel: "Hour wheel",
  hourClutch: "Slipping drive",
  brake: "Brake",
  second: "Seconds",
  hours: "12 hours",
  minutes: "30 minutes",
};
const regulatorSections: readonly Section[] = [
  "goingTrain",
  "regulator",
  "hairspring",
];
const chronoGroups: readonly (readonly View["clutchView"][])[] = [
  ["Pushers", "Hammer lift"],
  ["Clutch", "Teeth", "Movement"],
  ["Brakes", "Hours"],
  ["Hearts"],
];
const chronoText = {
  Ready:
    "The driving wheel keeps the coupling turning. Press Start and watch the teal spring push the arm around the split pivot beside the balance.",
  Running:
    "The spring holds the coupling in mesh. The broad screw stays still while the smaller screw on the jewel bridge travels with the wheel.",
  Stopped:
    "The lower cam has pushed the arm back against its spring. The coupling spins clear of the runner. The brake holds the reading until Start or Reset.",
};
const clutchMotion = {
  Engaging: {
    title: "Closing the gap",
    text: "The brake lifts as the coupling wheel moves toward the runner.",
  },
  Disengaging: {
    title: "Releasing the runner",
    text: "The coupling wheel moves away as the brake returns to the rim.",
  },
};
const rearStages: readonly [string, number, string][] = [
  [
    "Held",
    0,
    "The brake holds the seconds wheel at 18 seconds. The other wheel shows eight minutes on its 30-minute scale. Each gold heart turns with its own hand.",
  ],
  [
    "Release",
    0.23,
    "The reset pusher moves the catch aside. The brake lifts and the turquoise spring drives the hammer. Watch the two ends of the fork approach the gold hearts.",
  ],
  [
    "Turn",
    0.468,
    "A corner of the fork can reach a curved flank first. The off-center push turns the heart and its hand together. Follow the white dots toward the red marks.",
  ],
  [
    "Zero",
    0.69,
    "Both hands point to zero. The model seats each fork end against a flat. The minute jumper holds the reading. Any small gap at that end is unmeasured. The hour counter resets under the dial.",
  ],
];
const hourStages: readonly [string, number, string][] = [
  [
    "Held",
    0,
    "Follow the lower pusher on the right. Its rod starts clear of the gold slide. The slide rests against the curved heel of the blue hammer.",
  ],
  [
    "Trip",
    0.61,
    "The rear hammer has reset the seconds and minutes. The rod has just reached the slide. The hand at six still reads a little over three hours.",
  ],
  [
    "Press",
    0.74,
    "Press farther. The rod pushes the slide and turns the blue hammer. Watch the small pin near its tip lift the red lock. The flat end presses the heart, turning the hand back to twelve.",
  ],
  [
    "Zero",
    0.82,
    "The flat face seats against the heart. The hour hand points to twelve. The friction drive lets the recorder turn back without turning the barrel back.",
  ],
];
// Section along the lower pusher. Magnify the travel independently
// of the camera, using the same contact solution as the heel in pose().
function HeelContact({ phase }: { phase: number }) {
  const stroke = resetStroke(phase);
  const { angle, rodGap, travel } = slideContact(stroke);
  const clearance = Math.max(0, rodGap - hourLink.gap);
  const scale = 59;
  const rod = 13 + scale * buttonTravel * stroke;
  const slide = 13 + scale * (buttonTravel * takeUp + travel);
  const face = slide + 40;
  const length = hourLink.length * scale;
  const radius = hourLink.heelRadius * scale;
  const pivotX =
    53 + scale * buttonTravel + radius - length * Math.sin(pusherSlope);
  const heel = pivotX - length * Math.sin(angle - pusherSlope);
  const y = 141 - length * Math.cos(angle - pusherSlope);
  const label =
    phase >= 1
      ? "Released"
      : phase > 0.84
        ? "Returning"
        : clearance > 1e-6
          ? "Free travel"
          : angle < 1e-6
            ? "Heart seated"
            : angle < hourSwing - 1e-6
              ? "Hammer moving"
              : "First contact";
  return (
    <section className={s.study} aria-label="Hour reset contact">
      <div className={s.row}>
        <strong>{label}</strong>
        <span>{Math.round(stroke * 100)}% pressed</span>
      </div>
      <svg
        viewBox="0 0 258 161"
        role="img"
        aria-label={`Pusher section. ${label}. Rod to slide clearance ${clearance.toFixed(2)} model units.`}
      >
        <path d={`M2 23 H${rod} V44 H2Z`} fill="#727986" />
        <path d={`M${slide} 19 H${face} V48 H${slide}Z`} fill="#bc7917" />
        <path
          d={`M${heel} ${y} L${pivotX} 141 H216`}
          fill="none"
          stroke="#285a99"
          strokeLinejoin="round"
          strokeWidth="12"
        />
        <circle cx={heel} cy={y} r={radius} fill="#285a99" />
        <circle cx={pivotX} cy="141" r="13" fill="#285a99" />
        <circle cx={pivotX} cy="141" r="6" fill="#d2dbe6" />
        <path
          d={`M${rod} 15 V5 H${slide} V15`}
          fill="none"
          stroke="currentColor"
          visibility={clearance > 0.02 ? "visible" : "hidden"}
        />
        <g fontSize="13" fill="currentColor">
          <text x="2" y="68">
            Rod
          </text>
          <text x={slide + 3} y="68">
            Slide
          </text>
          <text x={heel + 21} y={y + 4}>
            Heel
          </text>
          <text x="143" y="124">
            Hour hammer
          </text>
          <text x="8" y="143">
            Pivot
          </text>
        </g>
      </svg>
      <p>
        This model shows the minimum slide travel. The rod reaches the slide
        after {Math.round(takeUp * 100)}% of the stroke. The heel returns the
        slide as the hammer opens. The real slide may move farther.
      </p>
    </section>
  );
}
function Timer({ seconds }: { seconds: number }) {
  const { time, tick } = reading(seconds);
  return (
    <div className={s.time} aria-label="Elapsed time">
      {time}{" "}
      <small>
        + {tick}/{calibre.frequency * 2} s
      </small>
    </div>
  );
}

// Leave room for the user to add a few turns without running the
// simulated movement down for several hours.
function openingClock() {
  return initialClock(36);
}

// The inset views the same strip from the caseback, even when the
// winding wheel hides the barrel in the main view.
function SpringInset({ clock }: { clock: Clock }) {
  const { rotation, compaction } = pose(clock);
  const { turns, knee } = springProfile(compaction);
  const count = springSpec.segments;
  const points = Array.from({ length: count + 1 }, (_, i) => {
    const t = (i * turns) / count;
    const r = springRadius(t, turns, knee);
    const a = (t - turns) * tau;
    return (r * Math.cos(a)).toFixed(3) + "," + (-r * Math.sin(a)).toFixed(3);
  });
  return (
    <svg
      className={s.inset}
      viewBox="-5.6 -5.6 11.2 11.2"
      aria-label="Live mainspring"
      role="img"
    >
      <circle r="5.5" fill="#101c2c" />
      <g transform={`rotate(${(-rotation.barrel * 360) / tau})`}>
        <polyline
          points={points.join(" ")}
          stroke="#e1eaf1"
          fill="none"
          strokeWidth={springSpec.width}
        />
        <circle r=".31" fill="#ff8962" cx={springSpec.outer} />
        <circle
          r=".31"
          fill="#45f6cc"
          cx={springSpec.inner}
          transform={`rotate(${turns * 360})`}
        />
      </g>
    </svg>
  );
}
function HandInset({ clock, hand }: { clock: Clock; hand: Hand }) {
  const angle = pose(clock).rotation[hand];
  const k = 44 / 205;
  const center = ([x, y]: readonly number[]) => [
    50 - (x * k) / dialScale,
    50 - (y * k) / dialScale,
  ];
  const [x, y] = center(
    registers.find((v) => v.id === hand)?.axis ?? pivots.center
  );
  return (
    <svg
      role="img"
      aria-label={"Live " + handPaths[hand].title}
      className={s.inset}
      viewBox="0 0 100 100"
    >
      <circle cx="50" cy="50" r="49" fill="#101c2c" />
      <circle
        cx="50"
        cy="50"
        r="44"
        fill="none"
        stroke="#d7e3ef"
        strokeWidth="6"
        pathLength="120"
        strokeDasharray="1 9"
      />
      {registers.map(({ axis, id }) => (
        <circle
          key={id}
          cx={center(axis)[0]}
          cy={center(axis)[1]}
          r={62.65 * k}
          fill="#34465c"
          stroke="#bfcbd9"
        />
      ))}
      <g
        transform={`translate(${x},${y}) rotate(${(angle * 360) / tau})`}
        fill="#45f6cc"
      >
        <polygon
          points={handProfile(hand)
            .map(([u, v]) => [-u * k, -v * k].join(","))
            .join(" ")}
          stroke="#45f6cc"
          strokeWidth=".72"
        />
        <circle r="3" />
      </g>
    </svg>
  );
}
function DriveMap({
  hand,
  onTrace,
}: {
  hand: Hand;
  onTrace: (id: Hand) => void;
}) {
  function output(id: Hand, label: string, location: string) {
    return (
      <button
        aria-label={"Trace " + handPaths[id].title}
        aria-pressed={hand === id}
        onClick={() => onTrace(id)}
      >
        {label}
        <small>{location}</small>
      </button>
    );
  }
  return (
    <details className={s.map}>
      <summary>Compare all six hand drives</summary>
      <span>Mainspring → barrel</span>
      <div className={s.forked}>
        <div>
          <strong>Center wheel</strong>
          <div className={s.forked}>
            <div>
              <span>Cannon pinion</span>
              {output("minute", "Minutes", "Center")}
              <span>
                Minute wheel
                <br />
                12 to 1
              </span>
              {output("hour", "Hours", "Center")}
            </div>
            <div>
              <span>Third → fourth</span>
              {output("second", "Seconds", "At nine")}
              <span>Drive + clutch</span>
              {output("sweep", "Stopwatch seconds", "Center")}
              <span>Finger + transfer</span>
              {output("minutes", "Elapsed minutes", "At three")}
            </div>
          </div>
        </div>
        <div>
          <strong>Slipping drive</strong>
          <span>Under the dial</span>
          {output("hours", "Elapsed hours", "At six")}
          <p>Independent of the minute counter.</p>
        </div>
      </div>
      <p>
        Follow each branch down from the barrel. Select a hand to trace each
        connection.
      </p>
    </details>
  );
}
const svgLock = (profile: LockPath) =>
  profile
    .map(
      (s, i) =>
        (!i ? "M" : s.length === 2 ? "L" : s.length === 4 ? "Q" : "C") +
        s.join(" ")
    )
    .join("") + "Z";
const lockOutline = svgLock(lockProfile);
const driveOutline = svgLock(frictionLeaf) + svgLock(frictionWindow);
const shoePoints = [shoeRadius, shoeRadius + shoeArc.width]
  .flatMap((r, j) =>
    Array.from({ length: 17 }, (_, i) => {
      const t =
        shoeArc.start + ((shoeArc.end - shoeArc.start) * (j ? 16 - i : i)) / 16;
      return [
        pivots.hourRecorder[0] - pivots.hourLock[0] + r * Math.cos(t),
        pivots.hourRecorder[1] - pivots.hourLock[1] + r * Math.sin(t),
      ].join(",");
    })
  )
  .join(" ");
// Dial-side projection. Both marks and the lock follow the live GLB pose.
// The dial-side insets use the same tooth contours, angular registration
// and shaft rotations as the solid wheels. Build each static path once.
function gearPath(radius: number, teeth: number, phase = 0) {
  return (
    "M" +
    gearOutline(radius, teeth, phase)
      .map(([x, y]) => x.toFixed(5) + " " + y.toFixed(5))
      .join("L") +
    "Z"
  );
}
const slipOutline = gearPath(recorder.wheel, recorder.teeth);
const recorderOutline = gearPath(
  recorder.pinion,
  recorder.leaves,
  pinionPhase(recorder)
);
const cannonOutline = gearPath(
  45,
  motionWorks[0].leaves,
  pinionPhase(motionWorks[0])
);

function HourDrive({ clock }: { clock: Clock }) {
  const { rotation: r } = pose(clock);
  const degrees = 360 / tau;
  const held = Math.abs(r.hourLock) < 0.001;
  const moving = transmitting(clock);
  const reset = clock.pusher === "lower" && clock.stroke > 0;
  const locked = held ? "Lock on" : "Lock clear";
  const drift = ((((r.hourClutch - r.barrel) * degrees) % 360) + 360) % 360;
  return (
    <section className={s.study} aria-label="Hour drive">
      <div className={s.row}>
        <strong>Friction drive</strong>
        <span>{locked}</span>
      </div>
      <svg
        viewBox="0 0 312 223"
        role="img"
        aria-label="The gold spring turns with the barrel. The green pinion stays meshed with the hour recorder wheel. The red lock holds or releases the wheel. The blue leaf pushes the lock back."
      >
        <g transform="translate(201 5) scale(-15.4 -15.4)">
          <g transform={`translate(${pivots.barrel.join(" ")})`}>
            <circle
              r={recorderMarks.backing}
              fill="#f7e9cc"
              stroke="#ccae7a"
              strokeWidth=".06"
            />
            <circle r={recorderMarks.flange} fill="#91cbbf" />
            <g transform={`rotate(${r.barrel * degrees})`} data-motion="spring">
              <path d={driveOutline} fillRule="evenodd" fill="#b26c0e" />
              {[-1, 1].map((side) => (
                <g
                  key={side}
                  transform={`translate(0 ${side * recorderMarks.screw})`}
                >
                  <circle r={recorderMarks.head} fill="#754610" />
                  <path
                    d="M-.307 -.013L.307 .013"
                    stroke="#ffe3ae"
                    strokeWidth={2 * recorderMarks.slotHalf}
                  />
                </g>
              ))}
              <circle cy="2.61" r=".17" fill="white" />
            </g>
            <g
              transform={`rotate(${r.hourClutch * degrees})`}
              data-motion="pinion"
            >
              <path d={slipOutline} fill="#13836c" />
              <circle cy=".85" r=".13" fill="white" />
            </g>
            <circle r={recorderMarks.pinionBore} fill="#f7e9cc" />
            <circle r=".512" fill="#405661" />
            <circle r=".218" fill="#d3dce1" />
          </g>
          <g
            transform={`translate(${pivots.hourRecorder.join(" ")}) rotate(${r.hourRecorder * degrees})`}
            data-motion="recorder"
          >
            <path d={recorderOutline} fill="#e0e6ed" />
            <circle
              cx={recorderMarks.port[0]}
              cy={recorderMarks.port[1]}
              r=".326"
              fill="#8896a8"
            />
            <circle
              cx={recorderMarks.rivet[0]}
              cy={recorderMarks.rivet[1]}
              r=".31"
              fill="#64778d"
            />
            <path
              d="M0 1.58V-.38"
              stroke="#143e65"
              strokeLinecap="round"
              strokeWidth=".16"
            />
            <circle r=".3" fill="#143e65" />
          </g>
          <g
            transform={`translate(${pivots.hourLock.join(" ")}) rotate(${r.hourLock * degrees})`}
            data-motion="lock"
            fill="#b44037"
          >
            <path d={lockOutline} />
            <polygon points={shoePoints} />
            <polygon
              points={lockRamp.map((point) => point.join(",")).join(" ")}
              transform={`rotate(${lockLink.ramp * degrees})`}
            />
            <circle r=".79" />
            <circle r=".25" fill="white" />
            <circle cx={lockPort[0]} cy={lockPort[1]} r=".43" fill="white" />
            <circle
              cx={returnPin[0]}
              cy={returnPin[1]}
              r={returnPinRadius}
              fill="white"
              stroke="#98291f"
              strokeWidth=".068"
            />
          </g>
          <circle
            cx={pivots.hourLock[0] + lockPort[0]}
            cy={pivots.hourLock[1] + lockPort[1]}
            r=".257"
            fill="#233a4d"
          />
          <g
            transform={`translate(${pivots.lockSpring.join(" ")}) rotate(${r.lockSpring * degrees})`}
            data-motion="return"
            fill="#245187"
          >
            <path d={svgLock(lockLeafPath(r.lockSpring))} />
            <circle cx={lockHook[0]} cy={lockHook[1]} r={hookRadius} />
          </g>
          <g
            transform={`translate(${pivots.lockSpring.join(" ")})`}
            fill="#245187"
          >
            <path d={svgLock(lockHeel)} />
            {lockStuds.map(([x, y]) => (
              <circle key={y} cx={x} cy={y} r=".176" fill="white" />
            ))}
            <circle r=".613" />
            <circle r=".24" fill="white" />
          </g>
        </g>
        <g fill="#253748" fontSize="12" textAnchor="middle">
          <text x="201" y="162">
            Hours
          </text>
          <text x="112" y="59" fill="#9f3027">
            Lock
          </text>
          <text x="260" y="21" fill="#864d01">
            Drive spring
          </text>
          <text x="281" y="151" fill="#0b6856">
            Pinion
          </text>
          <text x="61" y="212" fill="#245187">
            Return spring
          </text>
        </g>
        <path d="M121 64L135 95" stroke="#9f3027" />
        <path d="M262 25L260 53" stroke="#b26c0e" />
        <path d="M276 131L259 109" stroke="#13836c" />
        <path d="M62 196L72 167" stroke="#245187" />
      </svg>
      <div className={s.row}>
        <strong>Relative turn</strong>
        <span>{drift.toFixed(1)}°</span>
      </div>
      <p>
        {reset && !clock.hammer
          ? "The hour hammer lifts the lock and presses the heart again. The hand stays at zero."
          : reset
            ? "The hammer lifts the lock and turns the heart to zero. The pinion slips back under the gold spring. The blue spring returns the lock."
            : !moving && !held
              ? "The lock is clear. In this model the hour recorder counts only while the center clutch can transmit motion. The film doesn’t show the exact timing between them."
              : moving
                ? "Start lifts the red lock against the blue spring. Friction carries the green pinion along with the gold spring. The two white dots keep the same angle."
                : "The blue spring pushes the red lock against the steel wheel. That holds the green pinion still. The gold spring turns with the barrel, sliding over the pinion’s flange. Watch the two white dots drift apart."}
      </p>
    </section>
  );
}

// Stop at the same poses as the Primed and Stop buttons.
const primedPhase = 0.27;
const stoppedPhase = 0.68;
const primeStages: readonly [string, number, string][] = [
  [
    "Zero",
    0,
    "After reset, the turquoise spring holds the blue hammer against both hearts. On the first start the cam lifts the hammer so both counters can turn.",
  ],
  [
    "Lift",
    0.16,
    "The gold cam raises the blue hammer. As the hook rises it pushes the red catch aside. The two tips of the hammer lift clear of the hearts.",
  ],
  [
    "Primed",
    primedPhase,
    "The cam holds the blue hammer clear of both hearts. The red pin has slipped behind the hook. When the cam turns back at Stop, the hook will rest on that pin.",
  ],
  [
    "Stop",
    stoppedPhase,
    "The cam turns back. The blue hammer settles about one degree onto the red catch. Both faces stay clear of the hearts while the brake holds the seconds reading.",
  ],
  [
    "Reset",
    0.8,
    "The lower pusher slides the catch out of the hook’s path. The hammer spring presses the hammer against both hearts. The hour hammer works separately under the dial.",
  ],
];
// Magnify the loaded faces in caseback coordinates. These parts act
// at different heights on one pin, so show the projected contacts.
function CatchSection({ state }: { state: ReturnType<typeof pose> }) {
  const {
    rotation: r,
    translation: {
      hammerBolt: [x, y],
    },
  } = state;
  const [bx, by] = latch.bolt;
  const [dx, dy] = latch.ramp;
  const degrees = (angle: number) => (angle * 360) / tau;
  const pivot = ([a, b]: readonly number[], angle: number) =>
    `rotate(${degrees(angle)} ${a} ${b})`;
  const travel = Math.hypot(x - bx, y - by);
  const [shoeX, shoeLift] = state.translation.lowerLever;
  const withdrawing = shoeLift > 0.00001;
  const moving = travel > 0.00001;
  const [label, line1, line2] = withdrawing
    ? ["Reset stem", "The gold face pushes", "the pin up its slot."]
    : moving
      ? r.hammer < 0
        ? ["Entry ramp", "The blue ramp pushes", "the pin past the nose."]
        : ["Wire return", "The wire seats the pin", "behind the flat edge."]
      : r.hammer < 0
        ? ["Approach", "The pin rests clear", "of the blue hook."]
        : r.hammer > 0
          ? ["Cam support", "The hook clears", "the seated pin."]
          : ["Holding face", "The flat edge bears", "across the slot."];
  return (
    <svg
      viewBox="0 0 308 116"
      role="img"
      aria-label={`Reconstructed catch. ${line1} ${line2}`}
    >
      <rect width="138" height="116" rx="6" fill="#e9eef6" />
      <svg width="138" height="116" overflow="hidden" aria-hidden="true">
        <g
          transform={`translate(68 66) scale(78 -78) translate(${-bx} ${-by})`}
        >
          <g
            transform={`translate(${bx} ${by}) rotate(${degrees(latch.axis)})`}
          >
            <path
              d={`M0 0 V${latch.slotLength}`}
              stroke="#96a4b8"
              strokeWidth={2 * (latch.guideRadius + 0.007)}
              strokeLinecap="round"
            />
          </g>
          {/* The spring runs along the wide land. Draw it behind the
              two faces that bear on the narrower pilot ends. */}
          <circle
            data-motion="guide-land"
            cx={x}
            cy={y}
            r={latch.guideRadius}
            fill="#d98470"
          />
          <path
            transform={`translate(${shoeX} ${shoeLift})`}
            data-motion="shoe"
            d={`M${resetFace.map((p) => p.join(" ")).join(" L")} Z`}
            fill="#d79a37"
          />
          <path
            transform={`translate(${latch.bend.join(" ")}) rotate(${degrees(r.boltSpring)})`}
            data-motion="wire"
            d="M0 0 H4.19"
            stroke="#526984"
            strokeWidth={2 * latch.wire}
          />
          <path
            transform={`${pivot(pivots.hammer, r.hammer)} translate(${hook.join(" ")}) rotate(${degrees(latch.axis)})`}
            data-motion="hook"
            d={`M0 0 L${dx} ${dy} H0 Z`}
            fill="#3871a8"
            stroke="#3871a8"
            strokeWidth={2 * latch.hookRadius}
            strokeLinejoin="round"
          />
          <circle
            data-motion="pin"
            cx={x}
            cy={y}
            r={latch.radius}
            fill="#b5433d"
          />
        </g>
      </svg>
      <g fill="#283954" fontSize="12">
        <text x="150" y="22" fontWeight="600">
          {label}
        </text>
        <text x="150" y="45">
          {line1}
        </text>
        <text x="150" y="61">
          {line2}
        </text>
        <text x="150" y="97" fill="#576883">
          Reconstructed
        </text>
      </g>
    </svg>
  );
}
function HammerInset({ phase }: { phase: number }) {
  const c = primerClock(phase);
  const state = pose(c);
  const { rotation: r, translation } = state;
  const upper = -r.cam;
  const { rise, pinY } = hammerDiagram(r.hammer);
  const caught = r.hammer >= 0 && translation.hammerBolt[1] === latch.bolt[1];
  const held = caught && r.hammer === 0;
  return (
    <div className={s.study}>
      <svg
        viewBox="0 -18 308 190"
        role="img"
        aria-label="The upper cam lifts the hammer past the red catch. On Stop the hammer settles on the catch. Reset withdraws it."
      >
        <path
          stroke="#576883"
          strokeWidth="3.6"
          fill="none"
          d={`M24 30 Q100 13 148 ${81 - 124 * Math.tan(rise)}`}
        />
        <circle cx="24" cy="30" r="5" fill="#576883" />
        <g
          transform={`rotate(${(upper * 360) / tau} 101 118)`}
          data-motion="cam"
        >
          <path
            fill="#d99439"
            d={`M${diagramFace.join(" L")} Q45 106 46 118Q47 142 72 142L108 133Q129 118 108 103Z`}
          />
          <circle cx="101" cy="118" r="6" fill="#785128" />
          <circle cx="65" cy="101" r="3" fill="white" />
        </g>
        <g transform={`translate(244 122) rotate(${(-r.heart * 360) / tau})`}>
          <path
            fill="#d2b684"
            stroke="#977532"
            d="M-10 -19Q-34 -14 -22 14Q-12 28 0 16Q12 28 22 14Q34 -14 10 -19Z"
          />
          <circle r="5" fill="#785128" />
        </g>
        <g
          transform={`rotate(${(-rise * 360) / tau} 24 88)`}
          data-motion="hammer"
        >
          <path d="M24 82H216V69H269V103H216V94H24Z" fill="#3871a8" />
          <circle cx="24" cy="88" r="12" fill="#295680" />
          <circle cx="24" cy="88" r="5" fill="white" />
        </g>
        <g
          transform={`translate(164 ${pinY})`}
          opacity={caught ? 1 : 0}
          data-motion="catch"
        >
          <path d="M0 0L14 41" strokeWidth="7" stroke="#b5433d" />
          <circle r="7" fill="#b5433d" />
        </g>
        <g fontSize="12" textAnchor="middle" fill="#283954">
          <text x="83" y="14">
            Spring
          </text>
          <text x="244" y="-2">
            Hammer
          </text>
          <text x="76" y="164">
            Upper cam
          </text>
          <text x="167" y="146" fill="#a63a30">
            {held ? "Held" : caught ? "Seated" : "Clear"}
          </text>
          <text x="244" y="164">
            Heart
          </text>
        </g>
      </svg>
      <CatchSection state={state} />
    </div>
  );
}

// The marks sit on opposite sides of the same friction surface. Use the
// actual shaft and hand angles, including their phase after a correction.
function CannonFit({ clock }: { clock: Clock }) {
  const { center, cannon, minute, hour } = angles(clock);
  const degrees = (radians: number) => (radians * 360) / tau;
  const turn = (radians: number) => "rotate(" + degrees(radians) + ")";
  const delta = degrees(cannon - center) - clock.settingOrigin * 6;
  const change = (value: number) =>
    (value > 0.05 ? "+" : "") + Number(value.toFixed(1)) + "°";
  const { shifting } = crownStage(clock);
  const sliding =
    clock.setting && !shifting && clock.offset !== clock.offsetTarget;
  const status = shifting
    ? "Shifting"
    : sliding
      ? "Slipping"
      : clock.setting
        ? "Arbor held"
        : clock.paused
          ? "At rest"
          : "Turning together";
  const adjusted = Math.abs(delta) > 0.01;
  return (
    <section className={s.fit} aria-label="Hand drive">
      <div className={s.row}>
        <strong>Friction fit</strong>
        <span>{status}</span>
      </div>
      <svg
        viewBox="0 0 300 115"
        role="img"
        aria-label="Center arbor inside the cannon pinion and the two timekeeping hands"
      >
        <g transform="translate(70,57)">
          <g transform={turn(cannon)} data-drive="cannon">
            <path d={cannonOutline} fill="#2bc5b4" />
            <circle r="34" fill="#124b55" />
            <path d="M0 -29V-36" stroke="white" strokeWidth="4" />
          </g>
          <g transform={turn(center)} data-drive="arbor">
            <circle r="29" fill="#f1bc68" stroke="#0b1726" strokeWidth="1.6" />
            <circle r="25" fill="#78532b" />
            <path d="M0 -13V-29" stroke="white" strokeWidth="4" />
            <circle r="13" fill="#0d1a2b" stroke="#d5a455" strokeWidth="2" />
          </g>
        </g>
        <path
          d="M133 57H167M162 52L167 57L162 62"
          fill="none"
          stroke="#9cacc1"
          strokeWidth="1.5"
        />
        <g transform="translate(230,57)">
          <circle r="49" fill="#0d1928" stroke="#43566c" />
          <circle
            r="43"
            fill="none"
            stroke="#b7c7da"
            strokeWidth="6"
            pathLength="120"
            strokeDasharray="1 9"
            transform="rotate(-1.5)"
          />
          <path
            d="M-3 4V-26L0 -31L3 -26V4Z"
            transform={turn(hour)}
            data-drive="hour"
            fill="#e6edf6"
          />
          <path
            d="M-2 6V-37L0 -43L2 -37V6Z"
            transform={turn(minute)}
            data-drive="minute"
            fill="#48e2ce"
          />
          <circle r="4" fill="#0e1a29" stroke="#e4eff3" strokeWidth="2" />
        </g>
      </svg>
      <div className={s.fitKey}>
        <span>Center arbor</span>
        <span>Cannon pinion</span>
      </div>
      {clock.setting && (
        <div
          className={s.fitDelta}
          aria-label="Hand movement since pulling the crown"
        >
          <span>Minute {change(delta)}</span>
          <span>
            Hour {change(delta / (motionWorks[0].ratio * motionWorks[1].ratio))}
          </span>
        </div>
      )}
      <p>
        {shifting
          ? "The yoke shifts the sliding pinion. The center arbor stays inside its sleeve."
          : !clock.setting
            ? "The arbor grips the cannon pinion by friction. The two white marks keep their spacing as the train turns."
            : sliding
              ? "The outer mark moves around the stopped arbor. The minute hand turns with the sleeve."
              : adjusted
                ? "The cannon pinion slipped on the arbor. Push the crown in and the two marks will keep this new spacing."
                : "The balance has stopped. Turning the crown rotates the outer sleeve around the stationary center arbor."}
      </p>
    </section>
  );
}

export function Moonwatch() {
  const [view, setView] = useState(initialView);
  const [load, setLoad] = useState<"loading" | "ready" | "error">("loading");
  const [progress, setProgress] = useState<number>();
  const [playingReplay, setPlayingReplay] = useState(false);
  const [zoom, setZoom] = useState(100);
  const [large, setLarge] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [display, show] = useState(openingClock);
  const grid = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);

  const model = useRef<ReturnType<typeof mount> | null>(null);
  const clock = useRef(openingClock());
  const state = useRef(view);
  const route = useRef<{ query: string; href: string } | null>(null);
  const historyWrites = useRef<number[]>([]);
  const query = viewQuery(view);
  const [notesHref, setNotesHref] = useState(MOONWATCH_NOTES_PATH);

  useEffect(() => {
    if (new URLSearchParams(location.search).get("view") === "page")
      setNotesHref(MOONWATCH_NOTES_PATH + "?view=page");

    function restoreView(url: URL) {
      if (url.href === route.current?.href) return;
      const next = readView(url.searchParams, state.current);
      route.current = { query: viewQuery(next), href: url.href };
      const c = clock.current;
      if (c.setting && next.mode !== "Crown") {
        selectCrown(c, false, performance.now());
        show({ ...c });
      }
      setPlayingReplay(false);
      setView((v) => ({
        ...next,
        hand: next.mode === "Hands" ? next.hand : v.hand,
        timing: next.timing ?? v.timing,
        reset: v.reset + 1,
      }));
    }
    function navigate(event: MessageEvent) {
      if (
        event.source !== parent ||
        event.origin !== location.origin ||
        event.data?.type !== "desktop:navigate" ||
        typeof event.data.path !== "string"
      )
        return;
      const target = new URL(event.data.path, location.href);
      if (
        target.origin === location.origin &&
        target.pathname === location.pathname
      )
        restoreView(target);
    }
    const restoreLocation = () => restoreView(new URL(location.href));
    restoreLocation();
    window.addEventListener("popstate", restoreLocation);
    window.addEventListener("message", navigate);
    return () => {
      window.removeEventListener("popstate", restoreLocation);
      window.removeEventListener("message", navigate);
    };
  }, []);
  useEffect(() => {
    const previous = route.current;
    if (load !== "ready" || query === previous?.query) return;
    // WebKit can reject history updates during rapid inspection. Next also
    // replaces the entry after a push. Keep up to four changes per second
    // and publish the last selection if the user steps through more.
    const writes = historyWrites.current;
    const limit = 4;
    function publish() {
      if (route.current !== previous) return;
      const url = viewUrl(previous?.href ?? location.href, query);
      writes.push(performance.now());
      if (writes.length > limit) writes.shift();
      route.current = { query, href: url.href };
      if (window.frameElement?.hasAttribute("data-desktop-application")) {
        // Only the desktop owns history when the watch is embedded.
        parent.postMessage(
          { type: "desktop:open", path: url.href },
          location.origin
        );
      } else history.pushState(null, "", url);
    }
    const delay =
      writes.length < limit ? 0 : writes[0] + 1000 - performance.now();
    if (delay <= 0) return publish();
    const timer = window.setTimeout(publish, delay);
    return () => window.clearTimeout(timer);
  }, [load, query]);
  useEffect(() => {
    const previous = state.current;
    if (
      previous.mode !== view.mode ||
      previous.clutchView !== view.clutchView ||
      previous.section !== view.section ||
      previous.study?.runner !== view.study?.runner ||
      previous.study?.cover !== (view.dial ? undefined : view.study?.cover) ||
      (view.section === "hands" &&
        (previous.traceStep !== view.traceStep || previous.hand !== view.hand))
    )
      canvas.current
        ?.closest("[data-state]")
        ?.scrollIntoView({ block: "nearest" });
    const c = clock.current;
    if (
      (c.speed === 900 && !hourDriveView(view)) ||
      (c.speed === 60 &&
        (regulatorView(view) || view.section === "hairspring")) ||
      (c.speed === 0.01 &&
        !regulatorView(view) &&
        view.section !== "hairspring")
    ) {
      advance(c, performance.now());
      c.speed = 1;
    }
    // The dial temporarily hides the setting spring cutaway. Keep the
    // selected side of the spring for the return to the movement.
    state.current =
      view.dial && view.study?.cover ? { ...view, study: undefined } : view;
  }, [view]);
  // On phones the inspector can be below the viewport. Refocus the canvas
  // after the controls change height so the chosen detail is actually drawn.
  useEffect(() => {
    if (view.focus > 0 || view.angle !== "Straight")
      canvas.current
        ?.closest("[data-state]")
        ?.scrollIntoView({ block: "nearest" });
  }, [view.focus, view.angle]);
  function trace(hand: Hand, timing = state.current.timing ?? true) {
    if (clock.current.setting) position(false);
    setPlayingReplay(false);
    setView((v) => ({
      ...v,
      section: "hands",
      mode: "Hands",
      timing,
      hand,
      study: undefined,
      traceStep:
        hand === "hours" && !timing
          ? handPaths.hours.wheels.indexOf("hourClutch")
          : 0,
      angle: "Straight",
      selected: null,
      spread: 0,
      dial: false,
      reset: v.reset + 1,
    }));
  }
  function pick(id: Part | null, fitting?: Fitting) {
    const v = state.current;
    if (regulatorView(v) || (v.section === "mainspring" && !v.dial)) return;
    if (
      v.mode === "Chronograph" &&
      !v.dial &&
      ["Hours", "Brakes", "Hearts", "Hammer lift"].includes(v.clutchView)
    )
      return;
    if (id === "upperPusher" || id === "lowerPusher") {
      press(id === "upperPusher" ? "toggle" : "reset");
      return;
    }
    if (id === "crown") {
      if (v.mode === "Crown") turn(clock.current.setting ? 5 : 1);
      else change("Crown");
      return;
    }
    if (id === "switchTail" || id === "upperLever") {
      change("Chronograph", "full", {
        selected: id,
        fitting,
        focus: v.focus + 1,
      });
      return;
    }
    setView((v) => ({ ...v, selected: id, fitting }));
  }
  useEffect(() => {
    const c = clock.current;
    c.last = performance.now();
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches)
      c.paused = true;
    let active = true,
      frame = 0,
      stamp = 0,
      lastEngagement = c.engaged;
    const stop = () => {
      active = false;
      cancelAnimationFrame(frame);
      model.current?.destroy();
      model.current = null;
    };
    const fail = () => {
      if (!active) return;
      stop();
      setLoad("error");
    };
    function animate() {
      const now = performance.now();
      advance(c, now);
      if (
        now - stamp > 65 ||
        (c.engaged > 0 && c.engaged < 1) ||
        c.engaged !== lastEngagement
      ) {
        lastEngagement = c.engaged;
        show((last) =>
          last.paused === c.paused &&
          last.status === c.status &&
          last.recorded === c.recorded &&
          last.minuteCarry === c.minuteCarry &&
          last.draining === c.draining &&
          last.turns === c.turns &&
          last.turnsTarget === c.turnsTarget &&
          Math.floor(last.releases) === Math.floor(c.releases) &&
          last.engaged === c.engaged &&
          last.speed === c.speed &&
          last.pusher === c.pusher &&
          last.stroke === c.stroke &&
          last.pending === c.pending &&
          last.upperReturn === c.upperReturn &&
          last.offset === c.offset &&
          last.lift === c.lift
            ? last
            : { ...c }
        );
        stamp = now;
      }
      model.current?.draw(state.current, c, now);
      frame = requestAnimationFrame(animate);
    }
    import("./viewer")
      .then(({ mount }) => {
        if (!active) return;
        model.current = mount(canvas.current!, {
          pick,
          trace,
          zoom: setZoom,
          progress: setProgress,
          ready: () => setLoad("ready"),
          failure: fail,
        });
      })
      .catch(fail);
    frame = requestAnimationFrame(animate);
    return stop;
  }, [attempt]);
  useEffect(() => {
    if (!large) return;
    const close = (e: KeyboardEvent) => {
      if (e.key === "Escape") setLarge(false);
    };
    document.addEventListener("keydown", close);
    const old = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = old;
      document.removeEventListener("keydown", close);
    };
  }, [large]);
  const { mode, dial, spread, selected, section } = view;
  const cutaway = cutaways[section];
  const tracing = section === "hands";
  const runner = view.study?.runner;
  const cover = dial ? undefined : view.study?.cover;
  const path = tracePath(view);
  const flank =
    view.angle === "Crown side" ||
    (view.showCase && view.angle === "Left side");
  const explorerCrown =
    mode === "Explore" && (section === "keyless" || section === "hack");
  const chronoGroup =
    chronoGroups.find((group) => group.includes(view.clutchView)) ??
    chronoGroups[0];
  const priming =
    mode === "Chronograph" && !dial && view.clutchView === "Hammer lift";
  const explaining =
    priming ||
    (mode === "Chronograph" && !dial && view.clutchView === "Hearts");
  const phase = view.resetPhase;
  const stages = priming
    ? primeStages
    : view.hourSide
      ? hourStages
      : rearStages;
  const stepIndex = priming
    ? phase < 0.025
      ? 0
      : phase < 0.235
        ? 1
        : phase < 0.42
          ? 2
          : phase < 0.72
            ? 3
            : 4
    : view.hourSide
      ? phase < 0.12
        ? 0
        : phase < 0.62
          ? 1
          : phase < 0.8
            ? 2
            : 3
      : phase < 0.1
        ? 0
        : phase < 0.32
          ? 1
          : phase < 0.61
            ? 2
            : 3;
  const returned = phase > 0.84;
  const stroke =
    priming && (phase >= 1 || phase < primedPhase)
      ? { action: "start", end: primedPhase }
      : priming && phase < stoppedPhase
        ? { action: "stop", end: stoppedPhase }
        : { action: "reset", end: 1 };
  useEffect(() => {
    if (!explaining || !playingReplay || load !== "ready") return;
    // A stroke advances only the replay. The camera and live clock stay independent.
    const from = state.current.resetPhase;
    const end = stroke.end;
    const start = performance.now() - from * 7000;
    let frame = 0;
    function run(now: number) {
      const progress = Math.max(from, Math.min(end, (now - start) / 7000));
      setView((v) => ({ ...v, resetPhase: progress }));
      if (progress < end) frame = requestAnimationFrame(run);
      else setPlayingReplay(false);
    }
    frame = requestAnimationFrame(run);
    return () => cancelAnimationFrame(frame);
  }, [explaining, playingReplay, stroke.end, load]);
  function update(changes: Partial<View>) {
    if (changes.mode || changes.clutchView || changes.dial !== undefined)
      setPlayingReplay(false);
    if (
      explorerCrown &&
      changes.mode !== "Crown" &&
      clock.current.setting &&
      changes.section !== undefined &&
      !["keyless", "hack"].includes(changes.section)
    )
      position(false);
    setView((v) => ({
      ...v,
      ...(changes.clutchView !== undefined ||
      changes.section !== undefined ||
      changes.spread !== undefined ||
      changes.dial !== undefined
        ? { angle: initialView.angle }
        : {}),
      ...(changes.spread === 0 ||
      changes.dial !== undefined ||
      changes.section !== undefined
        ? { spaceAround: "", extraSpace: 8 }
        : {}),
      ...(changes.hand || changes.section ? { traceStep: 0 } : {}),
      ...(changes.traceStep !== undefined ||
      changes.section ||
      changes.hand ||
      (v.study?.cover &&
        (changes.dial !== undefined ||
          changes.spread !== undefined ||
          changes.mode))
        ? { study: undefined }
        : {}),
      ...(changes.selected !== undefined ? { fitting: undefined } : {}),
      ...changes,
    }));
  }
  function change(
    mode: Mode,
    section: Section = mode === "Escapement"
      ? "regulator"
      : mode === "Hands"
        ? "hands"
        : "full",
    detail: Partial<
      Pick<View, "selected" | "fitting" | "focus" | "clutchView" | "hourSide">
    > = {}
  ) {
    // A pinned tab can be used from the middle of a long gear table.
    if (grid.current && grid.current.getBoundingClientRect().top < 0)
      grid.current.scrollIntoView({ block: "start" });
    if (mode !== "Crown" && clock.current.setting) position(false);
    setPlayingReplay(false);
    // The canvas keeps its original pick callback for the life of the model.
    // Read the current settings whether a part or a tab triggered this change.
    const current = state.current;
    update({
      ...initialView,
      hand: current.hand,
      ...displayPreferences(current),
      mode,
      section,
      timing: current.timing ?? true,
      reset: current.reset + 1,
      ...detail,
    });
  }
  function chronoView(clutchView: View["clutchView"]) {
    if (clutchView === view.clutchView && explaining) return;
    update({
      clutchView,
      hourSide: false,
      resetPhase: 0,
      selected: null,
      reset: view.reset + 1,
    });
    if (
      clutchView === "Hammer lift" &&
      !window.matchMedia("(prefers-reduced-motion: reduce)").matches
    )
      setPlayingReplay(true);
  }
  function turn(amount: number) {
    turnCrown(clock.current, amount, performance.now());
    show({ ...clock.current });
  }
  function position(out: boolean) {
    selectCrown(clock.current, out, performance.now());
    show({ ...clock.current });
    update({ selected: null });
  }
  function press(action: "toggle" | "reset") {
    if (clock.current.setting) return;
    push(clock.current, action, performance.now());
    show({ ...clock.current });
  }
  function playback(speed?: Speed) {
    const c = clock.current;
    advance(c, performance.now());
    c.draining = false;
    if (speed) {
      c.speed = speed;
      if ((speed === 900 || speed === 0.01) && reserveSeconds(c))
        c.paused = false;
    } else if (!reserveSeconds(c)) wind(c, c.last);
    else c.paused = !c.paused;
    show({ ...c });
  }
  function flip() {
    update({
      dial: !dial,
      selected: null,
      section: mode === "Crown" ? section : "full",
      study: view.study,
      spread: 0,
      reset: view.reset + 1,
    });
  }
  const clutch = clutchState(display);
  const transition =
    clutch === "Engaging" || clutch === "Disengaging"
      ? clutchMotion[clutch]
      : null;
  const closeUp = mode === "Chronograph" && !dial;
  const partLabels = (
    <button
      className={s.switch}
      aria-label="Show part labels"
      onClick={() => update({ labels: !view.labels })}
      role="switch"
      aria-checked={view.labels}
    >
      Labels <span>{view.labels && <FiCheck />}</span>
    </button>
  );
  const cameraMenu = (views: View["angle"][]) => (
    <label className={s.row}>
      Camera
      <select
        value={view.angle}
        onChange={(e) =>
          update({
            angle: views[e.target.selectedIndex],
            selected: null,
            reset: view.reset + 1,
          })
        }
      >
        {views.map((angle) => (
          <option key={angle}>{angle}</option>
        ))}
      </select>
    </label>
  );
  function toggleDisplay(id: DisplayOption) {
    const changes: Partial<View> = { [id]: !view[id] };
    if (changes.showCase === false && selected && caseGroups.has(selected))
      changes.selected = null;
    if (
      view.spaceAround &&
      !explosion({ ...view, ...changes }).layers.some(
        (layer) => layer.name === view.spaceAround
      )
    )
      changes.spaceAround = "";
    update(changes);
  }
  const displaySettings = (
    <details className={s.more}>
      <summary>Display settings</summary>
      {displayOptions.map(([id, label]) => (
        <button
          key={id}
          className={s.switch}
          role="switch"
          aria-checked={view[id]}
          onClick={() => toggleDisplay(id)}
        >
          {label}
          <span>{view[id] && <FiCheck />}</span>
        </button>
      ))}
    </details>
  );
  const running = display.status === "Running";
  const driving = transmitting(display);
  const minuteStep = view.hand === "minutes" ? minuteInspection(display) : null;
  const crownMode = mode === "Crown" || explorerCrown;
  const crown = crownStage(display);
  const shiftText = display.setting
    ? "The stem is moving out. The yoke shifts the sliding pinion toward the setting wheel. The model stops the train only at full pull."
    : "The model releases the balance as soon as the inward stroke starts. The stem takes up the slack before the lever swings back.";
  const layers = spread ? explosion(view).layers : [];
  const layerIndex = layers.findIndex((a) => a.name === view.spaceAround);
  const handSetting = mode === "Crown" && !dial && section === "motion";
  const hacking = crownMode && !dial && section === "hack";
  const hourDrive = hourDriveView(view);
  const hoursLive = hourDrive && closeUp;
  const brakes = closeUp && view.clutchView === "Brakes";
  const hair = section === "hairspring";
  const regulator = regulatorView(view) || hair;
  const mainspring = section === "mainspring" && !dial;
  const goingTrain = section === "goingTrain";
  const speedOptions: Speed[] = hourDrive
    ? [...speeds, 900]
    : regulator
      ? beatSpeeds
      : speeds;
  const beat = regulator ? pausedBeat(display, hair) : null;
  const operating = closeUp && view.clutchView === "Pushers";
  const estimatedTravel =
    closeUp &&
    !operating &&
    !explaining &&
    !hoursLive &&
    view.clutchView !== "Movement";
  const reserveHours = reserveSeconds(display) / 3600;
  const full = fullyWound(display);
  const shot = cover
    ? cover === "seated"
      ? "Setting spring"
      : "Under the spring"
    : runner
      ? runnerAngles[runner]
      : tracing
        ? path.title
        : mainspring
          ? "Mainspring"
          : view.angle !== "Straight"
            ? view.angle
            : dial
              ? spread
                ? "Dial layers"
                : "Reverse panda"
              : crownMode
                ? crown.phase
                : spread
                  ? "Exploded"
                  : goingTrain
                    ? "Going train"
                    : mode === "Chronograph"
                      ? "Clutch"
                      : cutaway.label;
  const showPushers = mode === "Chronograph" && !explaining;
  const pushers = (
    <div className={s.pair}>
      <button
        className={s.primary}
        disabled={display.pending !== null}
        onClick={() => press("toggle")}
      >
        {running ? (
          <>
            <FiSquare />
            Stop
          </>
        ) : (
          <>
            <FiPlay />
            Start
          </>
        )}
      </button>
      <button
        disabled={running || display.pending !== null}
        onClick={() => press("reset")}
      >
        <FiRotateCcw />
        Reset
      </button>
    </div>
  );
  const timer = (
    <div className={s.timer} role="group" aria-label="Live chronograph">
      <div className={s.row}>
        <strong>Chronograph</strong>
        <span
          role="status"
          className={s.status}
          data-live={driving && !display.paused}
        >
          {display.pending
            ? display.pending === "reset"
              ? "Reset queued"
              : running
                ? "Stop queued"
                : "Start queued"
            : !reserveHours
              ? "Unwound"
              : display.paused && running
                ? "Paused"
                : running && !driving
                  ? "Engaging"
                  : !running && driving
                    ? "Disengaging"
                    : display.status}
        </span>
      </div>
      <Timer seconds={indicatedElapsed(display)} />
      {!showPushers && pushers}
    </div>
  );
  const study = <HourDrive clock={display} />;
  function resetLink(hourSide: boolean) {
    return (
      <button
        className={s.link}
        onClick={() =>
          change("Chronograph", "full", { clutchView: "Hearts", hourSide })
        }
      >
        {hourSide ? "See the hour reset" : "See how reset works"}{" "}
        <FiArrowRight />
      </button>
    );
  }
  const handList = (
    <div className={s.handList} aria-label="Choose a hand" role="group">
      <strong>Watch time</strong>
      <strong>Chronograph</strong>
      {["second", "sweep", "minute", "minutes", "hour", "hours"]
        .filter(isHand)
        .map((id) => (
          <button
            key={id}
            aria-pressed={id === view.hand}
            onClick={() => trace(id)}
          >
            {handPaths[id].title}
          </button>
        ))}
    </div>
  );
  const crownActions = (
    <div className={s.actionBar} role="group" aria-label="Crown controls">
      {display.setting ? (
        <div className={s.pair}>
          {[-15, -1, 1, 15].map((n) => (
            <button
              key={n}
              onClick={() => turn(n)}
              aria-label={
                (n < 0 ? "Back " : "Forward ") +
                Math.abs(n) +
                (Math.abs(n) === 1 ? " minute" : " minutes")
              }
            >
              {n > 0 ? "+" : "−"}
              {Math.abs(n)}
              <span className={s.unit}> min</span>
            </button>
          ))}
        </div>
      ) : (
        <div className={s.pair}>
          <button
            className={s.primary}
            onClick={() => turn(1)}
            disabled={full || display.turnsTarget > display.turns}
          >
            <FiRotateCcw className={s.windIcon} />
            Wind crown
          </button>
          <button
            onClick={() => turn(fullWind)}
            disabled={full || display.turnsTarget > display.turns}
          >
            Wind fully
          </button>
        </div>
      )}

      <button
        className={display.setting ? s.primary : undefined}
        aria-label={
          display.setting ? "Push crown in" : "Pull crown to set time"
        }
        onClick={() => position(!display.setting)}
      >
        {display.setting ? (
          <>
            Push<span className={s.crownWord}> crown</span> in
          </>
        ) : (
          <>
            Pull crown<span className={s.unit}> to set time</span>
          </>
        )}
      </button>
    </div>
  );
  const charge = (
    <>
      <div className={s.springRow}>
        <SpringInset clock={display} />
        <div>
          <div className={s.row}>
            <span>Power reserve</span>
            <output aria-label="Power reserve">
              {reserveHours.toFixed(1)} / {calibre.reserveHours} h
            </output>
          </div>
          <progress
            max={calibre.reserveHours}
            value={reserveHours}
            aria-label="Reserve remaining"
          />
        </div>
      </div>
      {!display.setting && !display.draining && (
        <button
          className={s.link}
          disabled={!reserveHours}
          onClick={() => {
            runDown(clock.current, performance.now());
            show({ ...clock.current });
          }}
        >
          Run down
          <FiArrowRight />
        </button>
      )}
      {!display.setting && (
        <details className={s.more}>
          <summary>Power reserve and torque</summary>
          <p className={s.fastNote}>
            {reserveHours > 0 ? (
              <>
                At this wind, about{" "}
                {Math.round(
                  (100 * energy(display).load) / energy(display).torque
                )}
                % of spring torque goes to the train and{" "}
                {driving ? "running recorder" : "slipping drive"} in the model.
                The rest reaches the escapement.{" "}
              </>
            ) : (
              "The drum has stopped. Wind the crown to restart it. "
            )}
            Run down advances five hours per second.
          </p>
        </details>
      )}
    </>
  );
  return (
    <section
      className={s.app}
      aria-label="Omega Speedmaster Professional movement explorer"
    >
      <div className={s.head}>
        <div className={s.title}>
          <h1 className="text-page-title">{MOONWATCH_TITLE}</h1>
          <a
            href={notesHref}
            className={s.notesLink}
            aria-label="Model notes"
            title="Model notes"
          >
            <FiInfo aria-hidden="true" /> <span>Model notes</span>
          </a>
        </div>
        <nav aria-label="Movement views">
          {tabs.map(([name, Icon]) => (
            <button
              key={name}
              title={name}
              aria-label={name}
              aria-pressed={mode === name}
              onClick={() => change(name)}
            >
              <Icon aria-hidden="true" />
              <span>{name}</span>
            </button>
          ))}
        </nav>
      </div>
      <div ref={grid} className={s.grid}>
        <div className={s.left}>
          <div
            className={s.stage}
            data-large={large}
            data-state={load}
            data-nosnippet=""
          >
            <div className={s.viewport}>
              <canvas
                ref={canvas}
                key={attempt}
                tabIndex={0}
                aria-label="3D movement. Drag or use arrow keys to rotate. Scroll, pinch, or use plus and minus to zoom."
                onKeyDown={(e) => {
                  if (e.key === "-" || e.key === "+" || e.key === "=")
                    model.current?.zoom(e.key === "-" ? 0.8 : 1.25);
                  else if (e.key.startsWith("Arrow")) {
                    e.preventDefault();
                    model.current?.rotate(
                      e.key === "ArrowRight"
                        ? 0.15
                        : e.key === "ArrowLeft"
                          ? -0.15
                          : 0,
                      e.key === "ArrowDown"
                        ? 0.15
                        : e.key === "ArrowUp"
                          ? -0.15
                          : 0
                    );
                  }
                }}
              />
              {Object.entries(callouts).map(([id, name]) => (
                <button
                  key={id}
                  hidden
                  className={s.tag}
                  data-part={id}
                  aria-label={
                    tracing
                      ? "Next drive step"
                      : id === "upperPusher"
                        ? "Upper pusher"
                        : id === "lowerPusher"
                          ? "Lower pusher"
                          : id === "crown"
                            ? "Turn crown"
                            : undefined
                  }
                  disabled={
                    id === "lowerPusher" &&
                    (running || display.pending !== null)
                  }
                  onClick={() =>
                    tracing
                      ? update({
                          traceStep: (view.traceStep + 1) % path.route.length,
                        })
                      : pick(
                          ["second", "hours", "minutes"].includes(id)
                            ? "dial"
                            : id === "pawl"
                              ? "upperLever"
                              : id === "nose"
                                ? "switchTail"
                                : id === "finger"
                                  ? "transfer"
                                  : isPart(id)
                                    ? id
                                    : null
                        )
                  }
                >
                  {tracing
                    ? path.route[view.traceStep]
                    : handSetting && id === "motion"
                      ? "Minute wheel"
                      : name}
                </button>
              ))}
              {explaining ? (
                <span className={s.figure} data-macro="">
                  Replay <i />{" "}
                  {priming
                    ? phase >= 1
                      ? "Zero"
                      : stages[stepIndex][0]
                    : "3:08:18"}
                </span>
              ) : hourDrive ? (
                <div className={s.indicator} role="status">
                  {display.pusher === "lower" && display.stroke > 0
                    ? "Resetting"
                    : display.paused
                      ? "Paused"
                      : driving
                        ? "Driving together"
                        : "Slipping"}
                </div>
              ) : brakes ? (
                <div className={s.indicator} role="status">
                  {rearResetting(display)
                    ? "Resetting"
                    : clutch === "Disengaging"
                      ? "Brake returning"
                      : clutch === "Engaging"
                        ? "Brake lifting"
                        : display.status === "Stopped"
                          ? "Brake applied"
                          : display.status === "Running"
                            ? "Brake clear"
                            : "Hammer holds zero"}
                </div>
              ) : crownMode ? (
                <span className={s.indicator} aria-hidden="true">
                  {display.setting
                    ? dialReading(display)
                    : reserveHours.toFixed(1) + " h reserve"}
                </span>
              ) : regulator ? (
                <div className={s.indicator}>
                  {beat?.label ?? cutaway.label}
                </div>
              ) : closeUp ||
                (mode === "Explore" &&
                  section === "chronograph" &&
                  !spread &&
                  !dial) ? (
                <div className={s.indicator} data-clutch={clutch} role="status">
                  {clutch === "Engaged" ? <FiLink /> : <FiSlash />}
                  Clutch {clutch.toLowerCase()}
                </div>
              ) : (
                <span className={s.figure} data-macro={cover ? "" : undefined}>
                  <span className={s.figureNumber}>
                    Fig. 0{dial ? 4 : spread ? 2 : mode === "Explore" ? 1 : 3}
                    <i />
                  </span>
                  {layerIndex >= 0
                    ? "Layer " + (layerIndex + 1) + " / " + layers.length
                    : hacking
                      ? "Balance stop"
                      : handSetting
                        ? "Hand setting"
                        : shot}
                </span>
              )}
              <span
                className={s.contact}
                data-contact=""
                data-clutch={clutch}
                hidden
                aria-hidden="true"
              />
              <div className={s.tools}>
                <button
                  title="Reset view"
                  aria-label="Reset view"
                  onClick={() => update({ reset: view.reset + 1 })}
                >
                  <FiRotateCcw />
                </button>
                <button
                  aria-label={large ? "Exit enlarged view" : "Enlarge view"}
                  title={large ? "Exit enlarged view" : "Enlarge view"}
                  onClick={() => setLarge(!large)}
                >
                  {large ? <FiMinimize /> : <FiMaximize />}
                </button>
              </div>
              <div className={s.zoom}>
                <button
                  aria-label="Zoom out"
                  onClick={() => model.current?.zoom(0.8)}
                >
                  <FiMinus />
                </button>
                <span>{zoom}%</span>
                <button
                  aria-label="Zoom in"
                  onClick={() => model.current?.zoom(1.25)}
                >
                  <FiPlus />
                </button>
              </div>
              {!display.setting && !explaining && (
                <div className={s.play}>
                  {display.draining ? (
                    <button
                      className={s.endRun}
                      onClick={() => playback(display.speed)}
                    >
                      End fast run
                    </button>
                  ) : (
                    <span className={s.speed}>
                      <select
                        aria-label="Playback speed"
                        title="Playback speed"
                        value={display.speed}
                        onChange={(e) =>
                          playback(speedOptions[e.currentTarget.selectedIndex])
                        }
                      >
                        {speedOptions.map((x) => (
                          <option key={x} value={x}>
                            {x}×
                          </option>
                        ))}
                      </select>
                      <FiChevronDown aria-hidden="true" />
                    </span>
                  )}

                  <button
                    aria-label={
                      !reserveHours
                        ? "Wind movement"
                        : display.paused
                          ? "Play movement"
                          : "Pause movement"
                    }
                    title={
                      !reserveHours
                        ? "Wind movement"
                        : display.paused
                          ? "Play movement"
                          : "Pause movement"
                    }
                    onClick={() => playback()}
                  >
                    {!reserveHours ? (
                      "Wind"
                    ) : display.paused ? (
                      <FiPlay />
                    ) : (
                      <FiPause />
                    )}
                  </button>
                </div>
              )}
              {explaining ||
              operating ||
              (crownMode && !dial && !mainspring) ? (
                <span className={s.modelHint}>
                  {explaining
                    ? priming
                      ? "Hammer lift"
                      : view.hourSide
                        ? "Zero is at twelve"
                        : "Red marks zero"
                    : operating
                      ? display.status === "Running"
                        ? "Cam · run"
                        : "Cam · stop"
                      : cover
                        ? crown.phase
                        : handSetting
                          ? crown.held
                            ? "Train held"
                            : "Friction drive"
                          : crown.held
                            ? "Rim held"
                            : "Rim free"}
                </span>
              ) : hourDrive ? (
                <span className={s.modelHint}>Hour drive</span>
              ) : estimatedTravel ? (
                large && <span className={s.modelHint}>Estimated travel</span>
              ) : (
                <span className={s.hints}>
                  Drag to rotate &nbsp; · &nbsp; Scroll to zoom
                </span>
              )}
              {load !== "ready" && (
                <div className={s.message}>
                  <Image
                    src={MOONWATCH_PREVIEW.url}
                    width={MOONWATCH_PREVIEW.width}
                    height={MOONWATCH_PREVIEW.height}
                    alt={MOONWATCH_PREVIEW.alt}
                    unoptimized
                    loading="eager"
                  />
                  <div role="status">
                    {load === "loading" ? (
                      <>
                        <span className={s.loading}>
                          {progress === 100
                            ? "Preparing the movement…"
                            : "Loading the movement…"}
                          {progress !== undefined && progress < 100 && (
                            <span aria-hidden="true"> {progress}%</span>
                          )}
                        </span>
                        <noscript>Enable JavaScript to explore in 3D.</noscript>
                      </>
                    ) : (
                      <>
                        The model needs WebGL 2 and a working download.
                        <button
                          onClick={() => {
                            setProgress(undefined);
                            setLoad("loading");
                            setAttempt((a) => a + 1);
                          }}
                        >
                          Try again
                        </button>
                      </>
                    )}
                  </div>
                  {load === "loading" && (
                    <div
                      className={s.download}
                      role="progressbar"
                      aria-label="Movement download"
                      aria-valuenow={progress}
                    >
                      {progress !== undefined && (
                        <span style={{ width: `${progress}%` }} />
                      )}
                    </div>
                  )}
                </div>
              )}
              {large && selected && !closeUp && (
                <div className={s.caption}>
                  {view.fitting?.title ?? parts[selected][0]}
                </div>
              )}
            </div>
            {crownMode && crownActions}
            {explaining && (
              <div
                className={s.actionBar}
                role="group"
                aria-label="Slow replay"
              >
                <button
                  className={s.primary}
                  onClick={() => {
                    if (phase >= 1) update({ resetPhase: 0 });
                    setPlayingReplay(!playingReplay);
                  }}
                >
                  {playingReplay ? <FiPause /> : <FiPlay />}
                  {playingReplay
                    ? "Pause"
                    : phase >= 1
                      ? "Replay"
                      : "Play"}{" "}
                  {stroke.action}
                </button>
                <input
                  type="range"
                  min="0"
                  max="1000"
                  aria-label={
                    priming ? "Hammer lift progress" : "Reset progress"
                  }
                  value={Math.round(phase * 1000)}
                  onChange={(e) => {
                    setPlayingReplay(false);
                    update({ resetPhase: Number(e.target.value) / 1000 });
                  }}
                />
              </div>
            )}
            {showPushers && (
              <div
                className={s.actionBar}
                role="group"
                aria-label="Chronograph pushers"
              >
                <span className={s.elapsed} aria-hidden="true">
                  {reading(indicatedElapsed(display)).time}
                </span>
                {pushers}
              </div>
            )}
          </div>
          {(runner ||
            showPushers ||
            mode === "Crown" ||
            mode === "Explore") && (
            <div className={s.under}>
              {runner ? (
                <button onClick={() => update({ study: undefined })}>
                  <FiRefreshCw /> Back to the finger
                </button>
              ) : mode === "Explore" ? (
                <>
                  <div className={s.views} role="group" aria-label="Watch view">
                    <button
                      aria-pressed={dial}
                      onClick={() =>
                        update({
                          section: "full",
                          dial: true,
                          spread: 0,
                          selected: null,
                          reset: view.reset + 1,
                        })
                      }
                    >
                      Dial
                    </button>
                    <button
                      aria-pressed={!dial && !spread}
                      onClick={() =>
                        update({
                          section: "full",
                          dial: false,
                          spread: 0,
                          selected: null,
                          reset: view.reset + 1,
                        })
                      }
                    >
                      Movement
                    </button>
                    <button
                      aria-pressed={!dial && !!spread}
                      onClick={() =>
                        update({
                          section: explorerCrown ? "keyless" : "full",
                          dial: false,
                          spread: 1,
                          selected: null,
                          reset: view.reset + 1,
                        })
                      }
                    >
                      Exploded
                    </button>
                  </div>
                  {dial ? (
                    <button
                      className={s.layerLink}
                      aria-pressed={!!spread}
                      onClick={() =>
                        update({
                          spread: spread ? 0 : 1,
                          selected: null,
                          reset: view.reset + 1,
                        })
                      }
                    >
                      <FiLayers />
                      {spread ? "Join dial" : "Separate dial"}
                    </button>
                  ) : (
                    partLabels
                  )}
                </>
              ) : (
                <button onClick={flip}>
                  <FiRefreshCw />
                  {dial ? "Show movement" : "Show dial"}
                </button>
              )}
              {estimatedTravel && !large && <span>Estimated travel</span>}
              {display.setting && (
                <span className={s.status}>
                  {crown.held ? "Balance stopped" : "Stopping balance"}
                </span>
              )}
            </div>
          )}
          {tracing && !reserveHours && (
            <button className={s.link} onClick={() => change("Crown")}>
              Wind the crown <FiArrowRight />
            </button>
          )}
          {tracing && <DriveMap hand={view.hand} onTrace={trace} />}
        </div>
        <aside className={s.side}>
          {mode === "Escapement" && (
            <div
              className={s.clutchViews + " " + s.regulatorViews}
              role="group"
              aria-label="Escapement views"
            >
              {regulatorSections.map((id) => (
                <button
                  key={id}
                  aria-pressed={section === id}
                  onClick={() =>
                    update({
                      section: id,
                      selected: null,
                      reset: view.reset + 1,
                    })
                  }
                >
                  {id === "regulator" ? "Impulse" : cutaways[id].label}
                </button>
              ))}
            </div>
          )}
          {tracing && (
            <div className={s.handPicker}>
              <div className={s.views} role="group" aria-label="Trace from">
                {[true, false].map((timing) => (
                  <button
                    key={String(timing)}
                    aria-pressed={!!view.timing === timing}
                    aria-label={
                      timing
                        ? "Rate from escape wheel"
                        : "Power from mainspring"
                    }
                    onClick={() =>
                      update({ timing, traceStep: 0, reset: view.reset + 1 })
                    }
                  >
                    {timing ? "Rate · Escape wheel" : "Power · Mainspring"}
                  </button>
                ))}
              </div>
              {handList}
            </div>
          )}
          {mode === "Crown" && !dial && (
            <div className={s.views} role="group" aria-label="Crown views">
              <button
                aria-pressed={!hacking && !handSetting && !cover && !mainspring}
                onClick={() =>
                  update({
                    section: "keyless",
                    spread: 0,
                    selected: null,
                    reset: view.reset + 1,
                  })
                }
              >
                Crown and stem
              </button>
              <button
                aria-pressed={mainspring}
                onClick={() =>
                  update({
                    section: "mainspring",
                    selected: null,
                    reset: view.reset + 1,
                  })
                }
              >
                Mainspring
              </button>
              <button
                aria-pressed={!!cover}
                onClick={() =>
                  update({
                    mode: "Crown",
                    section: "keyless",
                    study: crownStudy("seated"),
                    spread: 0,
                    selected: null,
                    reset: view.reset + 1,
                  })
                }
              >
                Setting spring
              </button>
              <button
                aria-pressed={handSetting}
                onClick={() =>
                  update({
                    mode: "Crown",
                    section: "motion",
                    spread: 0,
                    selected: null,
                    reset: view.reset + 1,
                  })
                }
              >
                Hand setting
              </button>
              <button
                aria-pressed={hacking}
                onClick={() =>
                  update({
                    section: "hack",
                    spread: 0,
                    selected: null,
                    reset: view.reset + 1,
                  })
                }
              >
                Balance stop
              </button>
            </div>
          )}
          {crownMode && (
            <div className={s.crownPanel}>
              <div className={s.row}>
                <strong>Watch time</strong>
                <span
                  className={s.status}
                  data-live={!display.setting && !display.paused}
                >
                  {crown.shifting
                    ? crown.phase
                    : display.setting
                      ? "Crown out"
                      : "Crown in"}
                </span>
              </div>
              <div className={s.time} aria-label="Watch time">
                {dialReading(display)}
              </div>
              {charge}
            </div>
          )}
          {cover && (
            <section className={s.study} aria-label="Setting spring detail">
              <button
                className={s.link}
                onClick={() =>
                  update({
                    study: crownStudy(cover === "seated" ? "lifted" : "seated"),
                    selected: null,
                  })
                }
              >
                {cover === "seated" ? "Lift the spring" : "Replace the spring"}{" "}
                <FiArrowRight />
              </button>
              <p>
                {cover === "seated"
                  ? "Pull the crown out or push it in. The gold pin lifts the turquoise finger as it crosses the ridge. Watch the finger settle behind the pin. How firmly it holds the pin depends on the spring tension."
                  : "Follow the gold lever from the groove in the stem to the turquoise yoke. The yoke shifts the sliding pinion between winding and setting. The two setting wheels turn around fixed posts."}
              </p>
              <p>
                The two notches are visible in the service photos. The travel
                and spring lift are estimates.
              </p>
            </section>
          )}
          {crownMode && !spread && !dial && !cover && !mainspring && (
            <p className={s.stepText}>
              {crown.shifting
                ? crown.phase === "Pulling"
                  ? "Shifting toward the setting wheel."
                  : "Shifting toward the winding pinion."
                : display.setting
                  ? "The sliding pinion engages the setting wheel. The model holds the balance at full pull. The going train stays meshed while the cannon pinion slips on the stationary center arbor."
                  : "The sliding pinion engages the winding pinion. The crown wheel turns the ratchet and winds the arbor. The stop is clear of the balance rim."}
            </p>
          )}
          {crownMode &&
            !cover &&
            !hacking &&
            !spread &&
            !mainspring &&
            (handSetting ? (
              <CannonFit clock={display} />
            ) : (
              <details className={s.more}>
                <summary>How the hands engage</summary>
                <CannonFit clock={display} />
              </details>
            ))}
          {(showPushers ||
            (mode === "Explore" &&
              !spread &&
              (section === "chronograph" ||
                section === "index" ||
                section === "motion" ||
                (section === "full" && display.status !== "Ready"))) ||
            (tracing && ["hours", "sweep", "minutes"].includes(view.hand))) &&
            timer}
          {mode === "Escapement" && regulator && (
            <section aria-label="Inspect a beat" className={s.study}>
              <div
                className={s.clutchViews}
                role="group"
                aria-label="Pause on a phase"
              >
                {(hair ? springTargets : beatTargets).map((target) => (
                  <button
                    key={target}
                    disabled={!reserveHours}
                    aria-pressed={beat?.target === target}
                    onClick={() => {
                      inspectBeat(clock.current, target, performance.now());
                      show({ ...clock.current });
                    }}
                  >
                    {target === "Lever" ? "Via lever" : target}
                  </button>
                ))}
              </div>
              <p>
                {hair
                  ? "The inner end turns with the balance. The outer stud stays fixed. The spacing between coils changes as the balance swings."
                  : (beat?.text ??
                    "The entry and exit jewels take turns locking the escape wheel. The impulse reaches the balance directly on one beat and through the fork on the next. The model leaves a small gap at each impulse jewel.")}
              </p>
              <details className={s.more}>
                <summary>How the watch keeps time</summary>
                <p>
                  Choose a phase to pause there. At 0.01×, one beat takes about
                  17 seconds.
                </p>
                <p>
                  The hairspring pulls the balance back toward center. Its
                  stiffness and the balance’s inertia set the frequency. At 3 Hz
                  the balance makes three full swings back and forth per second.
                  Each half swing unlocks the escapement once.
                </p>
                <p>
                  Six releases per second advance the eight-tooth star by three
                  teeth. A full turn takes 16 beats, about 2.67 seconds. Each
                  impulse replaces energy lost to friction. The model sets the
                  beat rate and the motion of the parts. It shows the path of
                  each impulse without calculating the force at the jewel.
                </p>
              </details>
            </section>
          )}
          {closeUp && (
            <div>
              <div
                className={s.clutchViews + " " + s.chronoViews}
                role="group"
                aria-label="Chronograph views"
              >
                {chronoGroups.map((group) => {
                  const primary = group[0];
                  return (
                    <button
                      key={primary}
                      aria-pressed={group === chronoGroup}
                      onClick={() => chronoView(primary)}
                    >
                      {primary === "Hearts" ? "Reset cams" : primary}
                    </button>
                  );
                })}
              </div>
              {chronoGroup.length > 1 && (
                <div
                  className={s.views}
                  role="group"
                  aria-label="Mechanism detail"
                >
                  {chronoGroup.map((item) => (
                    <button
                      key={item}
                      aria-pressed={item === view.clutchView}
                      onClick={() => chronoView(item)}
                    >
                      {item === "Pushers"
                        ? "Linkage"
                        : item === "Clutch"
                          ? "Coupling"
                          : item === "Brakes"
                            ? "Seconds"
                            : item === "Movement"
                              ? "Full movement"
                              : item}
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
          {closeUp && view.clutchView === "Movement" && (
            <>
              {cameraMenu(["Straight", "Macro", "Oblique"])}
              {displaySettings}
              {partLabels}
            </>
          )}
          {explaining && (
            <div className={s.replay}>
              {!priming && (
                <div
                  className={s.pair}
                  role="group"
                  aria-label="Reset mechanism"
                >
                  {["Seconds + minutes", "Elapsed hours"].map((label, i) => (
                    <button
                      key={label}
                      aria-pressed={view.hourSide === Boolean(i)}
                      onClick={() =>
                        update({ hourSide: Boolean(i), reset: view.reset + 1 })
                      }
                    >
                      {label}
                    </button>
                  ))}
                </div>
              )}
              <div className={s.steps} data-prime={priming}>
                {stages.map(([name, t], i) => (
                  <button
                    key={name}
                    aria-label={
                      priming && (name === "Stop" || name === "Reset")
                        ? name + " phase"
                        : undefined
                    }
                    aria-pressed={stepIndex === i}
                    onClick={() => {
                      setPlayingReplay(false);
                      update({ resetPhase: t });
                    }}
                  >
                    {name}
                  </button>
                ))}
              </div>
              <div className={s.info}>
                <h2>
                  {priming
                    ? [
                        "Held at zero",
                        "The cam lifts",
                        "The catch slips in",
                        "The catch holds",
                        phase >= 1 ? "Back at zero" : "The spring takes over",
                      ][stepIndex]
                    : returned
                      ? "Back at zero"
                      : view.hourSide
                        ? [
                            "The third heart",
                            "Hours still held",
                            "Press farther",
                            "Hour hand at zero",
                          ][stepIndex]
                        : [
                            "Two heart cams",
                            "Lift the brake",
                            "Turn the hearts",
                            "Seat the hammer",
                          ][stepIndex]}
                </h2>
                <p>
                  {priming
                    ? phase >= 1
                      ? "The spring holds the hammer against the two hearts again. Both hands are back at zero."
                      : stages[stepIndex][2]
                    : returned
                      ? view.hourSide
                        ? "The hour hammer withdraws and its heel pushes the slide back. The rod continues outward on its own. The lock holds the recorder at zero until Start. The bridge hides what finishes lifting the hammer."
                        : "The reset pusher springs back. The hammer stays on both hearts until you press Start. The brake stays clear."
                      : stages[stepIndex][2]}
                </p>
              </div>
              {priming ? (
                <HammerInset phase={phase} />
              ) : (
                view.hourSide && <HeelContact phase={phase} />
              )}
              <p className={s.footnote}>
                {priming
                  ? "The inset exaggerates the lift and shows one heart. Footage shows the small drop at Stop. The hidden cam face and pin travel are estimates. "
                  : view.hourSide
                    ? "The 3861 teardown shows the folded slide and hammer pin. The gap and timing are estimates. "
                    : "The third heart sits under the dial. Choose Elapsed hours to see it. "}
                The replay leaves the live chronograph unchanged.
              </p>
              {!priming && (
                <>
                  {!view.hourSide && (
                    <button
                      className={s.link}
                      onClick={() => chronoView("Hammer lift")}
                    >
                      What lifts the hammer? <FiArrowRight />
                    </button>
                  )}
                  <button
                    className={s.link}
                    onClick={() => trace("hours", false)}
                  >
                    Trace the hour recorder <FiArrowRight />
                  </button>
                </>
              )}
            </div>
          )}
          {operating && !selected && (
            <div
              className={s.sequence}
              aria-label="Pusher action"
              data-active={display.stroke > 0}
            >
              {(display.pusher === "lower"
                ? display.hammer > 0
                  ? ["Reset", "Lift brake", "Rear hammer", "Hours"]
                  : ["Reset", "Bolt", "Slide", "Hours"]
                : ["Upper pusher", "Lever", "Cam", "Clutch"]
              ).map((name, i) => (
                <span
                  key={name}
                  data-lit={
                    display.stroke > 0 &&
                    i ===
                      (display.pusher === "lower"
                        ? !display.hammer
                          ? display.stroke > 0.94
                            ? 0
                            : display.stroke > 0.39
                              ? 1
                              : display.stroke > 0.28
                                ? 2
                                : 3
                          : display.stroke > 0.94
                            ? 0
                            : display.stroke > 0.82
                              ? 1
                              : display.stroke > 0.39
                                ? 2
                                : 3
                        : Math.min(Math.floor((1 - display.stroke) * 12), 3))
                  }
                >
                  {name}
                </span>
              ))}
            </div>
          )}
          {hoursLive ? (
            <section className={s.info}>
              <h2>Hour brake and reset</h2>
              {study}
              <p>
                Follow the teal lever’s pin through the plate. It turns a short
                switch. The screw at the far end lifts the red lock on Start.
                During reset, a pin on the blue hammer lifts the same lock. The
                hidden joint is an estimate.
              </p>
              {resetLink(true)}
            </section>
          ) : brakes ? (
            <section className={s.info}>
              <h2>Seconds brake</h2>
              <p>
                Start lifts the red brake clear of the center wheel before the
                coupling engages. Stop moves the coupling away and seats the
                brake on the rim. Reset lifts the brake so the blue hammer can
                turn both hearts to zero.
              </p>
            </section>
          ) : tracing ? (
            <section className={s.info} aria-label={path.title + " power flow"}>
              <div className={s.row}>
                <div>
                  <div className={s.eyebrow}>{path.position}</div>
                  <h2>{path.title}</h2>
                </div>
                <HandInset hand={view.hand} clock={display} />
              </div>
              <RateTable
                path={path}
                timing={view.timing}
                current={view.traceStep}
                choose={(traceStep) => update({ traceStep })}
                noteForStep={
                  view.hand === "hours" &&
                  path.wheels[view.traceStep] === "barrel"
                    ? "The barrel also supplies the hour recorder through its own friction drive."
                    : (driveNotes[path.wheels[view.traceStep]] ?? path.note)
                }
              />
              {["sweep", "minutes", "hours"].includes(view.hand) && (
                <p className={s.footnote}>
                  {transition
                    ? transition.text
                    : running
                      ? "Chronograph running."
                      : display.pusher === "lower" && display.stroke > 0
                        ? display.hammer > 0
                          ? "The hammer is returning the hands to zero."
                          : "The hands stay at zero during another press."
                        : view.hand === "hours"
                          ? "The lock holds the recorder. The barrel spring slips over the pinion."
                          : view.hand === "minutes"
                            ? "The runner has stopped. If the tooth has passed the halfway point, the spring finishes the step."
                            : "The coupling spins clear of the runner. The hand is stationary."}
                </p>
              )}
              {view.hand === "minutes" && (
                <>
                  {runner ? (
                    <section aria-label="Under the runner" className={s.study}>
                      <div
                        className={s.views}
                        role="group"
                        aria-label="Runner views"
                      >
                        {runnerOrder.map((side) => (
                          <button
                            key={side}
                            aria-pressed={runner === side}
                            onClick={() => update({ study: runnerStudy(side) })}
                          >
                            {runnerAngles[side]}
                          </button>
                        ))}
                      </div>
                      <p aria-live="polite">
                        {runner === "back"
                          ? "The central wheel hides the finger from the back. Look underneath to see how the model places it."
                          : runner === "lifted"
                            ? "The model slides the finger inward on reset. The photos do not show what keeps it extended during a minute step."
                            : "The turquoise finger turns with the shaft. The model advances the transfer wheel one tooth per lap. A small gap remains between the tip and the tooth during the step."}
                      </p>
                      <p className={s.footnote}>
                        In the model the silver fork limits play along the
                        shaft. A separate brake stops the runner.
                      </p>
                    </section>
                  ) : (
                    <button
                      className={s.link}
                      onClick={() =>
                        update({
                          traceStep: path.wheels.indexOf("finger"),
                          study: runnerStudy("under"),
                        })
                      }
                    >
                      Look under the runner <FiArrowRight />
                    </button>
                  )}
                  <button
                    className={s.link}
                    disabled={!minuteStep}
                    onClick={() => {
                      inspectMinute(
                        clock.current,
                        performance.now(),
                        minuteStep?.minute
                      );
                      show({ ...clock.current });
                      if (!runner)
                        update({
                          traceStep: path.wheels.indexOf("counter"),
                        });
                    }}
                  >
                    {minuteStep?.finish
                      ? "Finish the step"
                      : "Pause on the next minute step"}
                    <FiArrowRight />
                  </button>
                  <p className={s.footnote}>
                    {display.paused && minuteStep?.halfway
                      ? runner
                        ? "The transfer wheel is halfway through its step. Finish the step to see the jumper take over."
                        : "The tooth has lifted the jumper. Finish the step to see the long spring push the pointed end into the next gap."
                      : "This advances the whole watch and uses its reserve. The timing and the way the finger yields during reset are estimates."}
                  </p>
                </>
              )}
              {hourDrive && resetLink(true)}
              {(view.hand === "minutes" || view.hand === "sweep") &&
                resetLink(false)}
              {hourDrive && study}
              <details className={s.more}>
                <summary>How this hand moves</summary>
                {view.timing && (
                  <p>
                    Start with six beats a second and work back through the
                    gears to the wheel that drives this hand. The mainspring
                    supplies the power.
                  </p>
                )}
                <p>{path.note}</p>
                <p className={s.footnote}>
                  {path.rate} · Hz measures turns per second at normal speed.
                </p>
              </details>
            </section>
          ) : explaining ? null : selected ? (
            <div className={s.info}>
              <div className={s.row}>
                <div className={s.eyebrow}>
                  {view.fitting ? parts[selected][0] : "Component"}
                </div>
                <button
                  aria-label="Close component"
                  onClick={() =>
                    update({ selected: null, reset: view.reset + 1 })
                  }
                >
                  <FiX />
                </button>
              </div>
              <h2>{view.fitting?.title ?? parts[selected][0]}</h2>
              <p>{view.fitting?.role ?? parts[selected][1]}</p>
              {!view.fitting && gearNotes[selected] && (
                <p className={s.footnote}>{gearNotes[selected]}</p>
              )}
              {selected === "upperLever" && operating && (
                <details className={s.more}>
                  <summary>How the pawl moves</summary>
                  <p className={s.footnote}>
                    In the footage the cam starts turning halfway through the
                    lever’s travel on Start and a quarter of the way through on
                    Stop. The exact contact between the pawl and cam is an
                    estimate.
                  </p>
                </details>
              )}
              {selected === "cam" && operating && (
                <button className={s.link} onClick={() => pick("switchTail")}>
                  Follow the lever <FiArrowRight />
                </button>
              )}
              {zoom < (selected === "escape" ? 600 : hair ? 365 : 400) &&
                selected !== "switchTail" &&
                selected !== "upperLever" &&
                !(selected === "cam" && zoom >= 340) && (
                  <button
                    className={s.link}
                    onClick={() => {
                      update({ angle: "Straight", focus: view.focus + 1 });
                    }}
                  >
                    Look closer <FiPlus />
                  </button>
                )}
            </div>
          ) : (
            <div className={s.info}>
              <div className={s.eyebrow}>
                {mainspring || mode === "Escapement"
                  ? mode
                  : mode === "Explore"
                    ? section === "full"
                      ? MOONWATCH_TITLE
                      : "3861  /  Cutaway"
                    : crownMode
                      ? handSetting
                        ? "Crown  /  Hand setting"
                        : "Crown and stem"
                      : "Elapsed time"}
              </div>
              <h2>
                {mainspring || mode === "Escapement"
                  ? cutaway.title
                  : flank
                    ? view.angle
                    : cover
                      ? "What holds the crown in place?"
                      : hacking
                        ? "Stopping the balance"
                        : handSetting
                          ? "Inside the motion works"
                          : crownMode
                            ? crown.shifting
                              ? "Shifting the crown"
                              : display.setting
                                ? "Set the hands"
                                : "Wind the watch"
                            : dial && mode === "Explore"
                              ? "Two dial plates"
                              : operating
                                ? display.pusher === "lower"
                                  ? display.stroke > 0
                                    ? display.hammer > 0
                                      ? "Reset hammer"
                                      : "Reset at zero"
                                    : "Hands at zero"
                                  : transition
                                    ? transition.title
                                    : display.status === "Running"
                                      ? "Cam engaged"
                                      : display.status === "Stopped"
                                        ? "Brake applied"
                                        : "The two pushers"
                                : mode === "Explore"
                                  ? cutaway.title
                                  : transition
                                    ? transition.title
                                    : running
                                      ? "Runner driven"
                                      : display.status === "Stopped"
                                        ? "Runner held"
                                        : "Runner at rest"}
              </h2>
              <p>
                {mainspring || mode === "Escapement"
                  ? cutaway.text
                  : flank
                    ? view.angle === "Crown side"
                      ? "The Ω stands proud of the polished crown face. Drag the watch slightly sideways to catch the light on the beveled edge."
                      : "The polished bevel twists into the brushed face of each lug. The flanks are brushed along the length of the case. Turn the front crystal off to see how far the dome rises above the bezel."
                    : crownMode && crown.shifting
                      ? shiftText
                      : cover
                        ? display.setting
                          ? "The pin is in the setting notch. The balance stop holds the gear train still while the crown turns the hands through the cannon pinion."
                          : "The pin is in the winding notch. The sliding pinion drives the winding pinion, which turns the crown wheel and ratchet."
                        : hacking
                          ? display.setting
                            ? "At full pull the bent end of the stop lever sits just short of the balance rim. The model assumes pressure across that small gap. Push the crown in to release the balance."
                            : "Pull the crown and watch the stop lever pivot toward the balance rim. In the model, the sliding pinion moves its short horn. Stopping the chronograph alone leaves the balance running."
                          : handSetting
                            ? display.setting
                              ? "The setting wheels turn the minute wheel. Its teeth turn the cannon pinion and minute hand. Its smaller pinion turns the hour wheel. The hour hand moves one twelfth as far."
                              : "The center arbor drives the cannon pinion and minute hand. The minute wheel reduces that motion for the hour hand. Pull the crown to see the setting wheels take over."
                            : crownMode
                              ? display.setting
                                ? "The setting lever moves the yoke, which slides the pinion from winding to setting. The model holds the balance at full pull. Turn the crown to move both hands through the minute wheel while the small seconds hand stays still."
                                : `The stem drives the crown wheel and the ratchet on the barrel arbor. Each full turn adds ${minutesPerWind} simulated minutes. On release, the click holds the last complete tooth. The reserve can settle just below 50 hours.`
                              : dial && mode === "Explore"
                                ? "Tilt the dial to see the raised metal Ω above the printed lettering. The black plate has three openings. The white plate below carries the scales for small seconds, elapsed minutes and elapsed hours."
                                : operating
                                  ? display.pusher === "lower"
                                    ? display.hammer > 0
                                      ? "The brake lifts. The rear hammer drops onto the seconds and minute hearts. The hour hammer follows under the dial."
                                      : "Press Reset again to move the bolt and the hour hammer. The rear hammer holds both hearts at zero until you press Start. Choose Reset cams for a slower look."
                                    : transition
                                      ? transition.text
                                      : display.status === "Stopped"
                                        ? "The upper pusher opened the clutch and applied the brake. Press Reset to see the pusher release the hammer and return the hands to zero."
                                        : display.status === "Running"
                                          ? "The lower cam turned away and the spring brought the coupling wheel into mesh. Press Stop to withdraw it and apply the brake."
                                          : "The upper pusher slides the lever on the left. Its pawl turns the cam, which lifts the hammer off both hearts. The footage hides the exact contact between the pawl and cam."
                                  : mode === "Explore"
                                    ? cutaway.text
                                    : transition
                                      ? "The arm swings about the split pivot beside the balance."
                                      : chronoText[display.status]}
              </p>
              {operating && (
                <p className={s.footnote}>
                  The hidden links and timing are estimates.
                </p>
              )}
              {operating && (
                <button className={s.link} onClick={() => pick("upperLever")}>
                  Follow upper pusher <FiArrowRight />
                </button>
              )}
              {operating && (
                <button
                  className={s.link}
                  onClick={() =>
                    update({ selected: "cam", focus: view.focus + 1 })
                  }
                >
                  Inspect switching cam <FiArrowRight />
                </button>
              )}
              {operating && (
                <button className={s.link} onClick={() => pick("switchTail")}>
                  Inspect cam follower <FiArrowRight />
                </button>
              )}
              {mode === "Explore" && section === "full" && !dial && (
                <div className={s.spec}>
                  <span>{calibre.jewels} jewels</span>
                  <span>{calibre.frequency} Hz</span>
                  <span>{calibre.reserveHours} h power reserve</span>
                </div>
              )}
            </div>
          )}
          {mode === "Explore" && (
            <div
              className={s.controls}
              data-first={!selected}
              data-nosnippet=""
            >
              {section === "full" &&
                !spread &&
                cameraMenu(
                  dial ? caseViews.filter((a) => a !== "Macro") : caseViews
                )}
              {!!spread && (
                <div className={s.separation}>
                  <label className={s.row}>
                    Separation
                    <input
                      aria-label="Layer separation"
                      type="range"
                      min={1}
                      max={300}
                      value={Math.round(spread * 100)}
                      aria-valuetext={Math.round(spread * 100) + "%"}
                      onChange={(e) =>
                        update({ spread: Number(e.target.value) / 100 })
                      }
                    />
                    <output>{Math.round(spread * 100)}%</output>
                  </label>
                  <label className={s.row}>
                    Space around
                    <select
                      aria-label="Space around"
                      value={view.spaceAround}
                      onChange={(e) =>
                        update({
                          spaceAround: e.target.value,
                          selected: null,
                        })
                      }
                    >
                      <option value="">All layers</option>
                      {layers.map((a) => (
                        <option key={a.name}>{a.name}</option>
                      ))}
                    </select>
                  </label>
                  {layerIndex >= 0 && (
                    <label className={s.row}>
                      Extra gap
                      <input
                        type="range"
                        aria-label="Extra gap"
                        min={0}
                        max={24}
                        step={0.5}
                        value={view.extraSpace}
                        aria-valuetext={view.extraSpace + " mm"}
                        onChange={(e) =>
                          update({ extraSpace: Number(e.target.value) })
                        }
                      />
                      <output>{view.extraSpace} mm</output>
                    </label>
                  )}
                  <div className={s.layerGuide} aria-live="polite">
                    {layerIndex < 0 ? (
                      <>
                        The {layers.length} layers run from dial to caseback.
                        Choose a layer to highlight it and open a gap on either
                        side.
                      </>
                    ) : (
                      <>
                        <strong>
                          {layerIndex + 1} of {layers.length} ·{" "}
                          {view.spaceAround}
                        </strong>
                        {[-1, 1].map((direction) => {
                          const next = layers[layerIndex + direction];
                          return (
                            next && (
                              <button
                                key={direction}
                                onClick={() =>
                                  update({
                                    spaceAround: next.name,
                                    selected: null,
                                  })
                                }
                              >
                                {direction < 0
                                  ? "Toward the dial"
                                  : "Toward the caseback"}{" "}
                                · {next.name}
                              </button>
                            )
                          );
                        })}
                        {view.spaceAround === "Cam and clutch" && (
                          <span>
                            The drive and coupling wheel stay in mesh. The
                            slotted fitting lifts with the split end of the
                            yoke, leaving a round opening in the train bridge.
                            During operation, the model holds the fitting still.
                          </span>
                        )}
                        {view.spaceAround ===
                          "Barrel cover and hour clutch" && (
                          <span>
                            The spring under the barrel presses against the hour
                            recorder drive. The two lift together.
                          </span>
                        )}
                        {view.spaceAround === "Crown wheel" && (
                          <span>
                            One rim meets the stem pinion and the ratchet. The
                            minute recorder shaft passes through an offset hole
                            in the fixed center disc.
                          </span>
                        )}
                        {view.spaceAround === "Ratchet and click" && (
                          <span>
                            The ratchet turns the barrel arbor. The spring
                            pushes the click between the teeth to prevent the
                            ratchet from turning back.
                          </span>
                        )}
                        {view.spaceAround === "Operating lever" && (
                          <span>
                            The prongs flank the pawl. The model adds a socket
                            below them. The pusher shoe moves with the lever
                            during a press and stays under the train bridge when
                            the lever lifts.
                          </span>
                        )}
                        {view.spaceAround === "Balance assembly" &&
                          !explorerCrown && (
                            <span>
                              The rim, hairspring and roller lift together. The
                              cock holds the upper end of the balance staff.
                            </span>
                          )}
                      </>
                    )}
                  </div>
                </div>
              )}
              <label className={s.row}>
                Inspect
                <select
                  aria-label="Inspect"
                  value={
                    selected ?? (section === "full" ? "" : "section:" + section)
                  }
                  onChange={(e) => {
                    const id = e.target.value;
                    if (id.startsWith("section:")) {
                      const next = id.slice(8);
                      if (isSection(next))
                        update({
                          section: next,
                          spread: 0,
                          dial: false,
                          selected: null,
                          reset: view.reset + 1,
                        });
                      return;
                    }
                    if (id === "switchTail" || id === "upperLever") {
                      pick(id);
                      return;
                    }
                    if (id === "upperPusher" || id === "lowerPusher") {
                      change("Chronograph", "full", { selected: id });
                      return;
                    }
                    update({
                      selected: isPart(id) ? id : null,
                      showCase: view.showCase || caseGroups.has(id),
                      section: sectionForPart(isPart(id) ? id : null),
                      dial: id === "dial",
                      spread: 0,
                      reset: view.reset + 1,
                    });
                  }}
                >
                  <option value="">Choose a view or part</option>
                  <optgroup label="Cutaways">
                    {Object.entries(cutaways)
                      .filter(
                        ([id]) =>
                          ![
                            "full",
                            "hands",
                            "mainspring",
                            "goingTrain",
                          ].includes(id)
                      )
                      .map(([id, item]) => (
                        <option key={id} value={"section:" + id}>
                          {item.label}
                        </option>
                      ))}
                  </optgroup>
                  <optgroup label="Components">
                    {Object.entries(parts).map(([id, [name]]) => (
                      <option key={id} value={id}>
                        {name}
                      </option>
                    ))}
                  </optgroup>
                </select>
              </label>
              {section === "full" && !(dial && spread) && displaySettings}
            </div>
          )}
          {mode === "Explore" && regulator && (
            <button
              className={s.link}
              onClick={() => change("Escapement", section)}
            >
              Inspect a beat <FiArrowRight />
            </button>
          )}
          {mainspring && (
            <button
              className={s.link}
              onClick={() => change("Escapement", "goingTrain")}
            >
              Follow the gears <FiArrowRight />
            </button>
          )}
          {goingTrain && <RateTable path={trainRoute} />}
        </aside>
      </div>
    </section>
  );
}
