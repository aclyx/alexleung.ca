import {
  calibre,
  chronoTeeth,
  escapeTeeth,
  keyless,
  minuteIndex,
  motionWorks,
  recorder,
  runnerStep,
  train,
} from "./mechanism";

export const parts = {
  barrel: [
    "Mainspring barrel",
    "Winding the crown coils a strip of steel. As it unwinds, the toothed barrel turns slowly and drives the center wheel.",
  ],
  center: [
    "Center wheel",
    "Look through the caseback for the coarse gold teeth crossing the balance rim. This wheel makes one turn per hour. The motion works pass that rotation to the minute hand and reduce it twelvefold for the hour hand. The finer wheel above it carries the chronograph seconds hand.",
  ],
  third: [
    "Third wheel",
    "The center wheel turns the pinion at the top of this shaft. Lower down, the third wheel drives the fourth wheel’s pinion.",
  ],
  fourth: [
    "Fourth wheel",
    "This shaft turns once a minute. It carries the small seconds hand and supplies the chronograph with its drive.",
  ],
  intermediate: [
    "Intermediate wheel",
    "The fourth wheel turns the small steel pinion. The larger brass wheel beneath it turns with the same shaft and drives the escape pinion. A 16-second pattern in two recordings suggests one possible speed for this shaft.",
  ],
  transfer: [
    "Minute transfer",
    "A finger under the central runner should push this wheel once a minute. The small bridge jewel marks the pivot. The model times the step separately because the estimated finger falls short of the tooth.",
  ],
  motion: [
    "Motion works",
    "Friction carries the cannon pinion with the center arbor during normal running. In setting mode the minute wheel turns the pinion around the stopped arbor and drives the hour wheel at one twelfth of the minute hand’s speed.",
  ],
  hourRecorder: [
    "Hour recorder",
    "A spring on the barrel grips a small pinion. Start lifts the lock from the hour recorder wheel. Stop holds the wheel and the spring slides over the pinion.",
  ],
  escape: [
    "Co-Axial escapement",
    "Successive beats alternate between a direct impulse to the balance and one through the lever. The loose wheel shows two levels of eight teeth. The two outer jewels stop the long teeth in turn.",
  ],
  balance: [
    "Balance wheel",
    "The silicon hairspring pulls the free-sprung balance back toward center. Three full oscillations a second give six beats.",
  ],
  drive: [
    "Driving wheel",
    "A split tube fits over the same shaft that carries small seconds. The drive keeps the coupling wheel turning when you stop the chronograph.",
  ],
  coupling: [
    "Lateral clutch",
    "Follow the curved arm past the triangular cap. On Start the lower cam turns away and a spring swings the arm toward the slotted stop. The coupling wheel reaches the runner. On Stop the cam pushes the rounded tip back. The hidden contact faces are estimates.",
  ],
  runner: [
    "Chronograph runner",
    "This wheel carries the central stopwatch hand. A forked spring presses up on the hub to steady it. A separate brake holds the rim when you stop timing.",
  ],
  counter: [
    "Minute counter",
    "Each minute, a tooth lifts the hooked jumper. The long leaf presses it into the next gap, holding the hand at three o’clock on its mark. The hand makes a full turn in 30 minutes.",
  ],
  supports: [
    "Chronograph hardware",
    "The cam and brake turn on fixed shoulders. The operating lever slides along two guides. Select a screw, spring or guide to see what it does.",
  ],
  switchTail: [
    "Cam follower",
    "This long lever controls the hour recorder. The cam moves its nose and the far end rocks toward the dial-side switch. The short tongue underneath belongs to the coupling yoke. The link through the plate is inferred.",
  ],
  balanceStop: [
    "Balance stop",
    "Pulling the crown rocks the bent seconds-stop lever toward the balance rim. The model puts its short horn in the sliding pinion groove and holds the balance at full pull. The contact and fold height are inferred.",
  ],
  cam: [
    "Switching cam",
    "Press Start or Stop and follow the red mark. Both cam plates rock around the fixed screw. The switching action changes the clutch and brake positions. As the pusher springs back, the curved jumper seats against the lower plate to hold the cam in position. The exact path of its tip is inferred.",
  ],
  hammer: [
    "Reset hammer",
    "On Start the cam lifts the hammer high enough for the catch to slide in. On Stop the hammer settles about one degree onto the catch. Restart lifts it clear. Reset withdraws the catch. The curved spring drives the two ends of the fork against the seconds and minute hearts. The model estimates the thickness of each end and its clearance.",
  ],
  brake: [
    "Brake",
    "On Stop, the clutch disengages and the curved end of the brake holds the seconds wheel. A stud links the brake to the yoke underneath it. The shape of the contact with the cam is an estimate.",
  ],
  bridge: [
    "Bridges",
    "The small striped bridge carries the jewel beside the balance rim. The curved bridge underneath carries the escape wheel and pallet fork. Lift the broad bridge to see the center wheel. Its bearing comes away with the bridge.",
  ],
  caseBand: [
    "Twisted lugs",
    "Four curved lugs hold the bracelet. A polished bevel sweeps from each brushed flank into the top of the lug. The crown side is wider to protect the pushers.",
  ],
  rim: [
    "Exhibition caseback",
    "A sapphire window reveals the chronograph works and the balance. The six recesses around the steel ring take a case opener.",
  ],
  plate: [
    "Mainplate",
    "The mainplate holds the wheel pivots. Two fixed pins beside the escapement limit how far the pallet fork can swing. Their spacing is estimated from service photographs.",
  ],
  crown: [
    "Crown and stem",
    "Turn the crown against the case to wind. Pull it out to stop the balance and set the hands.",
  ],
  slidingPinion: [
    "Sliding pinion",
    "The square end of the stem turns this pinion. Pull the crown and the setting lever rocks the yoke. The yoke slides the pinion along the square from the winding teeth toward the setting wheel.",
  ],
  windingWheel: [
    "Crown wheel",
    "The ring turns around a fixed disc and drives the ratchet. In this reconstruction the minute recorder shaft passes through an offset opening in the disc. Winding leaves the recorder still.",
  ],
  ratchet: [
    "Ratchet and click",
    "Wind slowly. A tooth lifts the click about its slotted screw. The long spring bears on the heel to push the tip back into the next space. The model estimates the return stroke.",
  ],
  settingGear: [
    "Setting wheels",
    "Two small steel wheels carry the turn of the pulled crown to the brass minute wheel. A friction fit lets the cannon pinion turn independently of the stopped train.",
  ],
  upperLever: [
    "Operating lever",
    "The copper rod pushes the teal lever, which slides and pivots under two screws. In the model the gold pawl tips toward a different cam tooth on each press. Its post rocks the blue yoke against the return spring.",
  ],
  upperPusher: [
    "Start and stop pusher",
    "The cap and rod move together. The wider inner end enters a recess in the plate and presses the operating lever. The hidden joint is inferred. A short connecting piece at the far end tips against the switching cam beneath the hammer.",
  ],
  lowerPusher: [
    "Reset pusher",
    "A shallow press moves the retaining pin and releases the rear hammer. A deeper press resets the hour recorder under the dial. The model puts the contact below the bridge. The screw above it stays clear. The hidden end is an estimate. The exploded view separates it from the rod to clear the barrel.",
  ],
  dial: [
    "Dial and hands",
    "Read hours and minutes at the center and running seconds at nine. The long center hand and the other two registers show elapsed time.",
  ],
} satisfies Record<string, [string, string]>;
export type Part = keyof typeof parts;
// Keep the inspector tied to the exact same specifications as the GLB.
export const gearNotes: Partial<Record<Part, string>> = {
  barrel: `Photo count · ${train[0].teeth} teeth on the drum`,
  center: `Estimated · ${train[0].leaves} pinion leaves and ${train[1].teeth} wheel teeth`,
  third: `Estimated · ${train[1].leaves} pinion leaves and ${train[2].teeth} wheel teeth`,
  fourth: `Estimated · ${train[2].leaves} pinion leaves and ${train[3].teeth} wheel teeth. The chronograph drive sits on this same shaft.`,
  intermediate: `Photo estimate · ${train[3].leaves} pinion leaves and ${train[4].teeth} wheel teeth. One turn in ${60 / train[3].ratio} seconds.`,
  escape: `Photo estimate · ${train[4].leaves} pinion leaves and ${escapeTeeth} star teeth`,
  transfer: `Photo estimate · ${minuteIndex.leaves} teeth. The transfer size changes its own step angle. The counter still advances by one tooth.`,
  motion: `Inferred pinions · ${motionWorks[0].leaves} driving ${motionWorks[0].teeth}, then ${motionWorks[1].leaves} driving ${motionWorks[1].teeth} teeth`,
  hourRecorder: `Inferred drive · ${recorder.teeth} teeth. The loose register shows ${recorder.leaves} teeth.`,
  drive: `Photo count · ${chronoTeeth.drive} teeth on the drive`,
  coupling: `Photo estimate · ${chronoTeeth.coupling} pointed teeth`,
  runner: `Photo estimate · ${chronoTeeth.runner} fine points`,
  counter: `Photo estimate · ${chronoTeeth.counter} teeth, one step per elapsed minute`,
  slidingPinion: `Estimated · ${keyless.slidingLeaves} leaves on the setting side`,
  windingWheel: `Photo count · ${keyless.windingPair.teeth} teeth. The loose pinion shows ${keyless.windingLeaves} outer teeth.`,
  ratchet: `Photo count · ${keyless.windingPair.leaves} teeth on the ratchet`,
  settingGear: `Estimated · ${keyless.slidingLeaves} → ${keyless.settingPair.teeth} → ${keyless.settingPair.leaves} → ${motionWorks[0].teeth} → ${motionWorks[0].leaves} teeth from stem to cannon pinion`,
};
export type Mode = "Explore" | "Escapement" | "Hands" | "Crown" | "Chronograph";
// Name the actual GLB groups for each route, in power-flow order.
export const handPaths = {
  minute: {
    title: "Minute hand",
    position: "Center · time",
    rate: "1 turn per hour",
    route: [
      "Mainspring",
      "Barrel",
      "Center wheel",
      "Cannon pinion",
      "Minute hand",
    ],
    wheels: ["coil", "barrel", "center", "cannon", "minute"],
    note: "The barrel drives the center wheel once per hour. A friction-fit tube on its shaft, the cannon pinion, carries the minute hand.",
  },
  hour: {
    title: "Hour hand",
    position: "Center · time",
    rate: "1 turn in 12 hours",
    route: [
      "Mainspring",
      "Barrel",
      "Center wheel",
      "Cannon pinion",
      "Minute wheel",
      "Hour wheel",
      "Hour hand",
    ],
    wheels: [
      "coil",
      "barrel",
      "center",
      "cannon",
      "motion",
      "hourWheel",
      "hour",
    ],
    note: "The hour hand shares the minute hand’s drive. The cannon pinion turns a compound minute wheel. Two gear reductions, 3 to 1 and 4 to 1, give one hour-hand turn for every twelve minute-hand turns.",
  },
  second: {
    title: "Small seconds",
    position: "9 o’clock · time",
    rate: "1 turn per minute",
    route: [
      "Mainspring",
      "Barrel",
      "Center wheel",
      "Third wheel",
      "Fourth wheel",
      "Small seconds",
    ],
    wheels: ["coil", "barrel", "center", "third", "fourth", "second"],
    note: "The fourth wheel carries the small hand at nine. The gears between it and the center wheel multiply the speed by 60. Small seconds keep ticking when you stop the chronograph.",
  },
  sweep: {
    title: "Chronograph seconds",
    position: "Center · elapsed",
    rate: "1 turn per minute",
    route: [
      "Mainspring",
      "Barrel",
      "Center wheel",
      "Third wheel",
      "Fourth wheel",
      "Drive wheel",
      "Coupling",
      "Central runner",
      "Chronograph seconds",
    ],
    wheels: [
      "coil",
      "barrel",
      "center",
      "third",
      "fourth",
      "drive",
      "coupling",
      "runner",
      "sweep",
    ],
    note: "The drive wheel shares a shaft with small seconds. Press Start and the spinning coupling wheel swings into the central runner. Only then does the long stopwatch hand move.",
  },
  minutes: {
    title: "Elapsed minutes",
    position: "3 o’clock · elapsed",
    rate: "1 step per minute",
    route: [
      "Mainspring",
      "Barrel",
      "Center wheel",
      "Third wheel",
      "Fourth wheel",
      "Drive wheel",
      "Coupling",
      "Central runner",
      "Finger",
      "Transfer wheel",
      "Minute counter",
      "Elapsed minutes",
    ],
    wheels: [
      "coil",
      "barrel",
      "center",
      "third",
      "fourth",
      "drive",
      "coupling",
      "runner",
      "finger",
      "transfer",
      "counter",
      "minutes",
    ],
    note: "As the long hand nears twelve, the transfer wheel advances the minute counter. A tooth lifts the hooked jumper. The long spring pushes it into the next gap.",
  },
  hours: {
    title: "Elapsed hours",
    position: "6 o’clock · elapsed",
    rate: "1 turn in 12 hours",
    route: [
      "Mainspring",
      "Barrel",
      "Slipping drive",
      "Hour recorder",
      "Elapsed hours",
    ],
    wheels: ["coil", "barrel", "hourClutch", "hourRecorder", "hours"],
    note: "The barrel drives this hand directly through a friction pinion. The 30-minute counter plays no part. Start lifts a lock from the hour recorder wheel. The gears stay meshed.",
  },
};
export const driveNotes: Record<string, string> = {
  escape:
    "Six beats a second advance the escape wheel by six half-teeth. Sixteen beats make a full turn.",
  intermediate:
    "The 78 teeth on this wheel drive the 13 leaves on the escape pinion. Six turns of the escape wheel correspond to one turn here.",
  coil: "Turn the crown. The inner end winds around the arbor. As the spring opens, its outer end turns the barrel.",
  minute:
    "The minute hand fits directly on the cannon pinion. Pull the crown to set it without turning the barrel.",
  hour: "The hour wheel carries the short hand on a hollow sleeve around the minute shaft.",
  second:
    "At nine, the hand sits on the fourth-wheel shaft. It keeps moving when you stop the chronograph.",
  sweep:
    "The long center hand turns with the runner. Stop disconnects the coupling and sets the brake.",
  minutes:
    "At three, the hand follows the counter one tooth at a time. It returns to the top every 30 minutes.",
  hours:
    "At six, this hand shares a shaft with the hour recorder and its reset heart. It moves between the minute jumps.",
  barrel:
    "The mainspring unwinds against the drum. Its outer teeth supply the going train.",
  center:
    "The barrel turns this wheel once per hour. The minute display and the seconds train branch here.",
  cannon:
    "The tube grips the center shaft by friction. It carries the minute hand and drives the hour reduction.",
  motion:
    "The cannon pinion drives the large gear around a fixed post on the plate. The smaller pinion turns the hour wheel.",
  hourWheel:
    "The large wheel turns once in twelve hours and carries the short center hand.",
  third:
    "This intermediate gear carries power from the center wheel to the fourth wheel.",
  fourth:
    "This shaft carries small seconds on the front and the chronograph drive on the back.",
  drive:
    "This wheel turns with the fourth wheel, even while the stopwatch is stopped.",
  coupling:
    "Start swings this wheel into the runner. In the model each tooth advances the runner by two of its finer gaps. Stop swings the wheel away.",
  runner:
    "The central runner carries both the long chronograph hand and the indexing finger.",
  finger:
    "The rounded tip approaches a tooth as the long hand nears twelve. The model times the step separately. The exact fit and return of the finger are still uncertain.",
  transfer:
    "This wheel turns the minute counter in the opposite direction. The hooked jumper settles into the next gap under pressure from its long spring.",
  counter:
    "The hand at three advances one division per minute. It circles in 30 minutes.",
  hourClutch:
    "Two screws hold the spring to the barrel. Trace the two narrow tips to the rim under the pinion. Start lets friction turn the pinion. Stop holds both gears still while the tips slide around the rim.",
  hourRecorder:
    "The hand at six turns with this wheel. Its own heart is on the same shaft.",
};
export type Hand = keyof typeof handPaths;
// Trace the speed constraint back through the going train, then follow
// the selected branch. Torque always comes from the barrel.
const trainIds = [
  "barrel",
  "center",
  "third",
  "fourth",
  "intermediate",
  "escape",
];
const trainNames = [
  "Barrel",
  "Center wheel",
  "Third wheel",
  "Fourth wheel",
  "Intermediate",
  "Escape wheel",
];
const branch = {
  minute: "center",
  hour: "center",
  second: "fourth",
  sweep: "fourth",
  minutes: "fourth",
  hours: "barrel",
};
function fromEscape(hand: Hand) {
  const path = handPaths[hand];
  const shared = branch[hand];
  const after = path.wheels.indexOf(shared) + 1;
  const from = trainIds.indexOf(shared);
  return {
    ...path,
    wheels: [...trainIds.slice(from).reverse(), ...path.wheels.slice(after)],
    route: [...trainNames.slice(from).reverse(), ...path.route.slice(after)],
  };
}
const timedHands = {
  minute: fromEscape("minute"),
  hour: fromEscape("hour"),
  second: fromEscape("second"),
  sweep: fromEscape("sweep"),
  minutes: fromEscape("minutes"),
  hours: fromEscape("hours"),
};
export function tracePath(v: Pick<View, "hand" | "timing">) {
  return (v.timing ? timedHands : handPaths)[v.hand];
}

type WheelRate = { period: number; ratio: string; indexed?: boolean };
const period = (seconds: number, ratio: string, indexed = false) => ({
  period: seconds,
  ratio,
  indexed,
});
const mesh = (driver: number, driven: number) => driver + " ÷ " + driven;
const shared = "Same shaft";
const escapePeriod = (2 * escapeTeeth) / (2 * calibre.frequency);
const intermediatePeriod = escapePeriod * train[4].ratio;
const fourthPeriod = intermediatePeriod * train[3].ratio;
const thirdPeriod = fourthPeriod * train[2].ratio;
const centerPeriod = thirdPeriod * train[1].ratio;
const drumPeriod = centerPeriod * train[0].ratio;
const motionPeriod = centerPeriod * motionWorks[0].ratio;
const hourPeriod = motionPeriod * motionWorks[1].ratio;
const couplingPeriod =
  (fourthPeriod * chronoTeeth.coupling) / chronoTeeth.drive;
const runnerPeriod =
  (couplingPeriod * chronoTeeth.runner) / (chronoTeeth.coupling * runnerStep);
const recorderPeriod = drumPeriod / recorder.ratio;
const counterPeriod = runnerPeriod * minuteIndex.teeth;
const wheelRates: Record<string, WheelRate> = {
  barrel: period(drumPeriod, "Spring drum"),
  center: period(centerPeriod, ""),
  third: period(thirdPeriod, ""),
  fourth: period(fourthPeriod, ""),
  intermediate: period(intermediatePeriod, ""),
  escape: period(escapePeriod, ""),
  second: period(fourthPeriod, shared),
  cannon: period(centerPeriod, "Friction fit · 1 to 1"),
  minute: period(centerPeriod, shared),
  motion: period(
    motionPeriod,
    mesh(motionWorks[0].leaves, motionWorks[0].teeth)
  ),
  hourWheel: period(
    hourPeriod,
    mesh(motionWorks[1].leaves, motionWorks[1].teeth)
  ),
  hour: period(hourPeriod, shared),
  drive: period(fourthPeriod, shared),
  coupling: period(
    couplingPeriod,
    mesh(chronoTeeth.drive, chronoTeeth.coupling)
  ),
  runner: period(
    runnerPeriod,
    `${chronoTeeth.coupling} × ${runnerStep} ÷ ${chronoTeeth.runner}`
  ),
  sweep: period(runnerPeriod, shared),
  finger: period(runnerPeriod, shared),
  transfer: period(
    runnerPeriod * minuteIndex.leaves,
    "1 tooth per lap · " + minuteIndex.leaves + " teeth",
    true
  ),
  counter: period(
    counterPeriod,
    mesh(minuteIndex.leaves, minuteIndex.teeth),
    true
  ),
  minutes: period(counterPeriod, shared, true),
  hourClutch: period(drumPeriod, "Friction drive · 1 to 1"),
  hourRecorder: period(recorderPeriod, mesh(recorder.teeth, recorder.leaves)),
  hours: period(recorderPeriod, shared),
};
export function rateFor(id: string, timing: boolean): WheelRate | undefined {
  const i = trainIds.indexOf(id);
  if (i < 0) return wheelRates[id];
  const pair = train[timing ? i : i - 1];
  return {
    ...wheelRates[id],
    ratio: pair
      ? timing
        ? mesh(pair.leaves, pair.teeth)
        : mesh(pair.teeth, pair.leaves)
      : timing
        ? 2 * calibre.frequency + " beats/s ÷ " + 2 * escapeTeeth
        : "Spring drum",
  };
}
export function rateRows(ids: readonly string[], timing: boolean) {
  return ids.flatMap((id, i) => {
    const rate = rateFor(id, timing);
    if (!rate) return [];
    const sec = Math.round(rate.period * 1000) / 1000;
    const time =
      sec < 60
        ? sec + " s"
        : sec < 3600
          ? sec / 60 + " min"
          : Math.floor(sec / 3600) +
            " h" +
            (sec % 3600 ? " " + (sec % 3600) / 60 + " min" : "");
    return [
      {
        id,
        i,
        time,
        ratio: rate.ratio,
        hz: Number((1 / rate.period).toPrecision(4)).toString(),
        indexed: rate.indexed,
      },
    ];
  });
}
export const trainRoute = { wheels: trainIds, route: trainNames };

export function isHand(id: string): id is Hand {
  return Object.hasOwn(handPaths, id);
}
export const cutaways = {
  mainspring: {
    label: "Mainspring",
    title: "Inside the barrel",
    text: "Wind the crown and the inner end of the spring turns with the arbor, drawing the coils inward. As the watch runs, the arbor stays put. The spring opens against the wall and turns the barrel, which drives the center wheel.",
    tags: ["barrel"],
  },
  goingTrain: {
    label: "Gear train",
    title: "From barrel to escapement",
    text: "The barrel turns the center wheel once an hour. The next two pairs multiply the speed by 8 and 7½, so the fourth wheel turns once a minute. The intermediate wheel drives the escape wheel, which advances half a tooth per beat.",
    tags: ["center", "third", "fourth", "intermediate", "escape"],
  },
  full: {
    label: "Caseback",
    title: "Calibre 3861",
    text: "One mainspring powers both the watch and its chronograph. When you start the chronograph, a clutch wheel swings into mesh to drive the central seconds hand.",
    tags: ["bridge", "drive", "balance", "cam"],
  },
  hands: {
    label: "Hand drives",
    title: "Trace a hand",
    text: "Follow each hand back to the wheel that turns it.",
    tags: [],
  },
  keyless: {
    label: "Crown and stem",
    title: "Winding and setting",
    text: "Turn the crown to wind. Pull it out to slide the pinion into the setting train and stop the balance.",
    tags: ["crown", "slidingPinion", "balanceStop"],
  },
  hack: {
    label: "Balance stop",
    title: "Stopping the balance",
    text: "The bent end of the stop lever swings toward the rim. At full pull the model holds the balance still.",
    tags: ["balance", "balanceStop"],
  },
  chronograph: {
    label: "Under the bridge",
    title: "Minute counter",
    text: "Lift the engraved bridge to see the runner and the counter. The two large jewels support their pivots. The smaller jewel supports the transfer wheel shown loose in the next photograph. Its tooth shape is an estimate.",
    tags: ["runner", "drive", "counter", "coupling"],
  },
  index: {
    label: "Minute transfer",
    title: "One step per minute",
    text: "Start the chronograph and pause on the next minute step. Watch a tooth lift the hooked jumper. A separate spring pushes the jumper into the next gap. The photo shows the transfer pivot. The shape of the finger that drives the wheel is an estimate.",
    tags: ["transfer", "counter", "finger"],
  },
  train: {
    label: "Going train",
    title: "From spring to seconds",
    text: "With the bridges off, follow the barrel through the center and third wheels to small seconds. Their output speeds are fixed by the hands. Internal tooth counts are estimates.",
    tags: ["barrel", "center", "third", "fourth"],
  },
  hairspring: {
    label: "Balance spring",
    title: "Inside the balance",
    text: "The gold stud holds the outer end. The green dot follows the inner collar as the balance swings. Follow the middle turns as they draw inward, then open out. The spring pulls the balance back toward center three times each way per second.",
    tags: [],
  },
  regulator: {
    label: "Escapement",
    title: "Between impulses",
    text: "The balance rim is hidden so you can see where the roller pin meets the fork. The tooth profiles, guard and timing are estimates.",
    tags: ["intermediate", "escape"],
  },
  motion: {
    label: "Under the dial",
    title: "Two ways to count hours",
    text: "The center gears drive the hour hand continuously. Start the chronograph to engage the separate recorder at six. The barrel drives the recorder through the small pinion beside it.",
    tags: ["motion", "hourRecorder"],
  },
  plate: {
    label: "Mainplate",
    title: "Pivot locations",
    text: "The circular seats show where each shaft meets the plate in this reconstruction. The center, third and fourth wheels follow the exposed 3861 train.",
    tags: ["plate"],
  },
};
export type Section = keyof typeof cutaways;
export function sectionForPart(id: Part | null): Section {
  if (id === "balanceStop") return "hack";
  if (
    id &&
    [
      "crown",
      "windingWheel",
      "settingGear",
      "slidingPinion",
      "ratchet",
    ].includes(id)
  )
    return "keyless";
  if (id === "motion" || id === "hourRecorder") return "motion";
  if (id === "balance") return "hairspring";
  if (id === "intermediate" || id === "escape") return "regulator";
  if (id === "transfer") return "index";
  if (id === "barrel" || id === "third" || id === "fourth" || id === "center")
    return "train";
  if (id === "plate") return "plate";
  if (
    id === "hammer" ||
    id === "counter" ||
    id === "brake" ||
    id === "runner" ||
    id === "switchTail" ||
    id === "upperLever" ||
    id === "supports" ||
    id === "cam"
  )
    return "chronograph";
  return "full";
}

export type Fitting = {
  title: string;
  role: string;
  detail?: string;
};
export type FittingSeat = Fitting & {
  x: number;
  y: number;
  z: number;
  r: number;
  height: number;
};
// Several independent fittings share an exploded layer. Keep the
// screw descriptions from the model when the user hits a screw head.
const hardware: Record<string, [string, string]> = {
  boltGuide: [
    "Hammer catch guide",
    "The pin slides along the slot. One leg of the bent wire pushes it back when you release the reset pusher. The lining and the way the other leg sits in the slot are estimates.",
  ],
  runnerSpring: [
    "Runner friction spring",
    "The fork sits under the chronograph seconds wheel. It steadies the hand as the wheel turns. The bend and contact height are estimates.",
  ],
  returnPost: [
    "Return spring post",
    "The spring stays on this post when the yoke lifts off. Separate the yoke and spring to see the notch at the free end. The model places the moving pin inside that notch. The yoke hides their contact in the photograph.",
  ],
  jumperPost: [
    "Spring mounting post",
    "The cam jumper and the hammer return spring share this post. Two pins locate the spring feet.",
  ],
  camStop: [
    "Pin under the cam",
    "This fixed pin lies under the upper cam plate. The photographs leave its contact with the cam uncertain.",
  ],
  carrierScrew: [
    "Coupling yoke retainer",
    "The wide hole around the shank lets the yoke swing. Its pivot is at the other end.",
  ],
  springFixing: [
    "Coupling spring mounting",
    "The screw holds the spring at its foot. The other end pushes the coupling yoke toward the runner.",
  ],
};

export function chronographFitting(
  detail: string,
  seats: FittingSeat[] = [],
  hit?: Fitting
): Fitting | undefined {
  const description = hardware[detail];
  const seat =
    hit ?? (description ? undefined : seats[detail === "innerGuide" ? 1 : 0]);
  if (seat) return { ...seat, detail };
  if (!description) return;
  const [title, role] = description;
  return { title, role, detail };
}

// The transfer and finger mesh below the runner. Keep every part on its
// live shaft. Lifting the runner hides its web without changing the clock.
export const runnerAngles = {
  under: "Underneath",
  lifted: "Runner lifted",
  back: "Caseback",
};
export type RunnerAngle = keyof typeof runnerAngles;

export function runnerStudy(runner: RunnerAngle): NonNullable<View["study"]> {
  return {
    runner,
    visible:
      runner === "lifted"
        ? ["levers", "finger", "transfer"]
        : ["levers", "finger", "runner", "transfer"],
    highlight: "finger",
    target: [-0.7, 0],
    span: 6.2,
    roll: 0,
  };
}

export function crownStudy(
  cover: "seated" | "lifted"
): NonNullable<View["study"]> {
  const lifted = cover === "lifted";
  return {
    cover,
    visible: [
      "settingLever",
      "yoke",
      "yokeSpring",
      "stem",
      "slidingPinion",
      "windingPinion",
      "settingGear",
      "settingIdler",
      "motion",
      "plate",
      "dialPlate",
      ...(lifted ? [] : ["settingBridge"]),
    ],
    roll: 0,
    target: lifted ? [-9.13, 2.38] : [-11.45, 3.78],
    span: lifted ? 15.9 : 6.38,
  };
}

export type View = {
  // The side-by-side service study uses the same poses, finishes and
  // deforming springs as the site, with only the exposed layers visible.
  study?: {
    runner?: RunnerAngle;
    cover?: "seated" | "lifted";
    visible: readonly string[];
    highlight?: string;
    roll: number;
    span: number;
    target: readonly [number, number];
  };
  hand: Hand;
  traceStep: number;
  timing?: boolean;
  hourSide: boolean;
  angle: "Straight" | "Macro" | "Oblique" | "Left side" | "Crown side";
  showCase: boolean;
  frontGlass: boolean;
  rearGlass: boolean;
  clutchView:
    | "Movement"
    | "Clutch"
    | "Teeth"
    | "Pushers"
    | "Hearts"
    | "Hammer lift"
    | "Brakes"
    | "Hours";
  resetPhase: number;
  section: Section;
  mode: Mode;
  spread: number;
  spaceAround: string;
  extraSpace: number;
  labels: boolean;
  dial: boolean;
  selected: Part | null;
  fitting?: Fitting;
  focus: number;
  reset: number;
};
export function regulatorView(v: View) {
  return v.section === "regulator";
}
// Display choices stay local to the viewer when a tab or history entry changes.
export function displayPreferences({ showCase, frontGlass, rearGlass }: View) {
  return { showCase, frontGlass, rearGlass };
}
export function hourDriveView(v: View) {
  return (
    (v.section === "hands" &&
      v.hand === "hours" &&
      (!v.timing || v.traceStep >= trainIds.length - 1)) ||
    (v.mode === "Chronograph" && !v.dial && v.clutchView === "Hours")
  );
}
export const initialView: View = {
  hand: "second",
  traceStep: 0,
  hourSide: false,
  angle: "Straight",
  showCase: true,
  frontGlass: true,
  rearGlass: true,
  clutchView: "Pushers",
  resetPhase: 0,
  section: "full",
  mode: "Explore",
  spread: 0,
  spaceAround: "",
  extraSpace: 8,
  labels: false,
  dial: false,
  selected: null,
  focus: 0,
  reset: 0,
};

// Dial to back. The gaps are for inspection, independent of the assembled
// heights in the GLB. The three views share membership and ordering.
type Assembly = {
  name: string;
  members: string[];
  z: number;
  dial?: number;
  crown?: number;
};
function layer(
  name: string,
  z: number,
  ids: string,
  section?: { dial?: number; crown?: number }
): Assembly {
  return { name, z, members: ids.split(" "), ...section };
}
const stemParts = "crown stem windingPinion slidingPinion";
// Use GLB group names. The crystals share the case band's inspection ID,
// and the bezel shares the dial's. The moving controls stay operable.
export const caseGroups: ReadonlySet<string> = new Set([
  "caseBand",
  "bezel",
  "rim",
  "upperSleeve",
  "lowerSleeve",
]);
const assemblies = [
  // Crystal and bezel
  layer("Front crystal", -50, "frontGlass"),
  layer("Bezel", -48, "bezel"),

  // Hands
  layer("Chronograph seconds", -43, "sweep", { dial: -10 }),
  layer("Minute hand", -42, "minute", { dial: -7.2 }),
  layer("Hour hand", -41, "hour", { dial: -4.4 }),
  layer("Subdial hands", -40, "second minutes hours", { dial: -1.6 }),

  // Dial, registers and the works on the dial side of the mainplate
  layer("Black step dial", -28, "dial", { dial: 4 }),
  layer("White register plate", -27.5, "subplate", { dial: 13 }),
  layer("Dial support", -24.7, "dialSupport"),
  layer("Curved blade and screw", -24.35, "dialBlade"),
  layer("Setting bridge", -24, "settingBridge"),
  layer("Hour lock and spring", -23, "hourLock lockSpring"),
  layer("Hour bridge", -22, "hourBridge"),
  layer("Hour recorder", -21, "hourSwitch hourHammer hourSlide hourRecorder"),
  layer("Hour wheel", -19.5, "hourWheel", { crown: -14 }),
  layer("Setting lever and yoke", -18, "settingLever yoke yokeSpring", {
    crown: -11,
  }),
  layer(
    "Motion and setting wheels",
    -16.5,
    "cannon motion settingGear settingIdler",
    { crown: -8 }
  ),
  layer("Mainplate", -15, "dialPlate plate"),

  // Case, crown and pushers
  layer(
    "Case and controls",
    -5,
    "caseBand upperSleeve lowerSleeve upperPusher lowerPusher upperPusherRod lowerPusherRod " +
      stemParts,
    { crown: -5 }
  ),

  // Barrel, going train and escapement
  layer("Balance stop", 1, "balanceStop", { crown: -2 }),
  // The recorder's friction drive is captive under the barrel.
  layer("Barrel cover and hour clutch", 2, "barrel hourClutch", {
    crown: 0,
  }),
  layer("Mainspring", 3.5, "coil", { crown: 2.5 }),
  layer("Drum and toothed rim", 5, "lid"),
  layer("Crown wheel", 6.5, "windingWheel", { crown: 4 }),
  // Section the lower rod at its broad end. Its inner flat runs over
  // the drum when pressed and cannot leave axially with the cap.
  layer("Reset input section", 7.25, "lowerLever"),
  layer("Ratchet and click", 8, "arbor ratchet click clickSpring", {
    crown: 5.5,
  }),
  // Rear to plate, each rim clears the next pinion on its way out.
  layer("Escapement wheels", 10, "intermediate escape"),
  layer("Fourth wheel", 11.5, "fourth"),
  layer("Third wheel", 13, "third"),
  layer("Pallet fork", 14.5, "fork"),
  layer("Escapement bridge", 16.5, "escapeBridge"),
  layer("Balance assembly", 18, "balance roller spring", { crown: 11 }),
  layer("Center wheel", 18.5, "center"),
  // The bearings and the outer rim lift together in DTK 29.
  layer("Train bridge", 19, "bridge centerBridge"),
  // The support lip projects over the balance. Straight axial separation
  // lifts it first. DTK 23 shows a different service removal sequence.
  layer("Intermediate wheel bridge", 19.5, "intermediateBridge"),
  layer("Balance cock", 20.5, "balanceCock"),

  // Chronograph
  // Keep the drive in mesh with the coupling wheel as the carrier lifts.
  // The pawl, cam and clutch carrier interlock with their supports.
  layer(
    "Cam and clutch",
    29,
    "pawl cam camPivot levers camJumper arm clutchSpring drive coupling boltSpring boltGuide hammerBolt"
  ),
  layer("Transfer wheel", 30, "transfer"),
  layer("Chronograph wheels", 31, "runner counter finger heart minuteHeart"),
  layer("Operating lever", 32, "upperLever"),
  layer("Yoke return spring", 32.3, "tripSpring"),
  layer("Operating yoke", 32.6, "resetTrip"),
  layer("Minute jumper", 32.8, "minuteLeaf minuteJumper jumperSeat"),
  layer("Pusher and guide screws", 33.7, "startPivot buttonScrews"),
  layer("Chronograph brake", 35, "brake brakePivot"),
  layer("Reset hammer", 36, "hammer hammerFeet"),
  layer("Hammer spring", 36.7, "hammerSpring"),
  layer("Hour recorder yoke", 37.4, "switchTail supports"),
  layer("Chronograph bridge", 38.1, "works"),

  // Caseback
  layer("Caseback", 48, "rim"),
  layer("Rear crystal", 50, "rearGlass"),
];
export function explosion(v: View) {
  const section = v.dial
    ? "dial"
    : v.section === "keyless" || v.mode === "Crown"
      ? "crown"
      : "z";
  const layers = assemblies
    .filter(
      (a) =>
        a[section] !== undefined &&
        (!a.members.includes("frontGlass") || v.frontGlass) &&
        (!a.members.includes("rearGlass") || v.rearGlass)
    )
    .map((a) => {
      if (section === "crown") {
        if (a.members.includes("barrel"))
          return layer("Barrel", a.z, "barrel", { crown: a.crown });
        if (a.members.includes("stem"))
          return layer("Crown and stem", a.z, stemParts, { crown: a.crown });
      }
      if (!v.showCase && a.members.some((id) => caseGroups.has(id))) {
        return {
          ...a,
          name: "Crown and pushers",
          members: a.members.filter((id) => !caseGroups.has(id)),
        };
      }
      return a;
    })
    .filter((a) => a.members.length > 0);
  const center = layers.findIndex((a) => a.name === v.spaceAround);
  const offsets: Record<string, number> = {};
  layers.forEach((part, i) => {
    const gap = center < 0 ? 0 : Math.sign(i - center) * v.extraSpace;
    for (const id of part.members)
      offsets[id] = part[section]! * v.spread + gap;
  });
  return { layers, offsets };
}

export const openingDuration = 1350;

// The outer layers lift first. A larger displacement always starts earlier
// on the same side, so shafts and seats cannot overtake one another.
export function openingOffset(distance: number, progress: number) {
  const reach = Math.min(1, Math.abs(distance) / 50);
  const start = 0.44 - 0.36 * reach;
  const t = Math.max(0, Math.min(1, (progress - start) / (1 - start)));
  return distance * (t * t * (3 - 2 * t));
}
