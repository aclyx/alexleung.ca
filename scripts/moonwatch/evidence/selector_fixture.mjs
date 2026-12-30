// A stock dimension check needs both sides equally available. Keep
// this manufacturing fixture separate from ordinary playback.
import {
  keyless,
  pose as playback,
  settingAngle,
  settingSpringAngle,
  stopAngle,
  yokeAngle,
  yokeReturnAngle,
} from "../../../src/features/moonwatch/mechanism.ts";

export function selectorPose(clock) {
  const p = playback(clock);
  if (process.argv.includes("--centred")) {
    const t = clock.lift;
    const lift = t * t * (3 - 2 * t);
    p.translation.slidingPinion[0] =
      keyless.slidingAxis + keyless.selectorTravel * lift;
    p.rotation.settingLever = settingAngle(lift);
    p.rotation.settingBridge = settingSpringAngle(lift);
    p.rotation.yoke = yokeAngle(lift);
    p.rotation.yokeSpring = yokeReturnAngle(p.rotation.yoke, 0.009);
    p.rotation.balanceStop = stopAngle(lift);
  }
  return p;
}
