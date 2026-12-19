// Animation clips as keyframe data (degrees, frames at 30 fps) and a seekable evaluator.
// Conventions: shoulderPitch 0 = arm down, 90 = forward, 180 = up; shoulderRoll 0 = against body, 90 = straight out;
// hipPitch + = leg forward; headYaw + = to the left of the character; headPitch + = down; torsoPitch + = lean forward.
// Timings measured on the reference (reconstruction report D, section 8); rig-space angles are estimates.
import { evalTrack, Key } from "../core/ease";
import { Registry } from "../core/registry";

export type Pose = Record<string, number>;
export type Clip = { loop?: boolean; period?: number; tracks: Record<string, Key[]> };

export const clips = new Registry<Clip>("clip");
const both = (name: string, keys: Key[]) => ({ ["L." + name]: keys, ["R." + name]: keys });

clips.add("rest", { tracks: {} });
clips.add("shrugOut", { tracks: both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 40, ease: "backOut" }, { f: 3, v: 42 }, { f: 15, v: 35, ease: "settle" }]) });
clips.add("wave", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 165, ease: "snap" }, { f: 26, v: 165 }, { f: 28, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 72, ease: "snap" }, { f: 8.75, v: 24, ease: "sine" }, { f: 14.5, v: 72, ease: "sine" }, { f: 20.25, v: 24, ease: "sine" }, { f: 26, v: 72, ease: "sine" }, { f: 28, v: 0, ease: "snap" }],
  },
});
clips.add("handUpQuick", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 120, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 2, v: 15, ease: "snap" }] } });
clips.add("pointUp", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 135, ease: "snap" }, { f: 3, v: 145, ease: "backOut" }, { f: 5, v: 140 }, { f: 18, v: 140 }, { f: 20, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 20, ease: "snap" }, { f: 18, v: 20 }, { f: 20, v: 0, ease: "snap" }],
  },
});
clips.add("armsUp", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 2, v: 160, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 20, ease: "snap" }]) } });
clips.add("castForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 7, v: 95, ease: "snap" }, { f: 9, v: 90 }], torsoPitch: [{ f: 0, v: 0 }, { f: 9, v: 0 }, { f: 11, v: -10, ease: "snap" }] } });
clips.add("castUpBoth", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 150, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: 25, ease: "snap" }]) } });
clips.add("reachForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 62, ease: "snap" }] } }); // arm held forward and down, as in S24
clips.add("presentPlate", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 14, v: 80, ease: "smooth" }] } });
clips.add("cheerLoop", {
  loop: true, period: 12,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 150 }, { f: 6, v: 175, ease: "sine" }, { f: 12, v: 150, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 175 }, { f: 6, v: 150, ease: "sine" }, { f: 12, v: 175, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 20 }]),
    rootY: [{ f: 0, v: 0 }, { f: 3, v: 0.15, ease: "sine" }, { f: 6, v: 0, ease: "sine" }, { f: 9, v: 0.15, ease: "sine" }, { f: 12, v: 0, ease: "sine" }],
  },
});
clips.add("walk", {
  loop: true, period: 20,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: -30 }, { f: 10, v: 30, ease: "sine" }, { f: 20, v: -30, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 30 }, { f: 10, v: -30, ease: "sine" }, { f: 20, v: 30, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 35 }, { f: 10, v: -35, ease: "sine" }, { f: 20, v: 35, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -35 }, { f: 10, v: 35, ease: "sine" }, { f: 20, v: -35, ease: "sine" }],
  },
});
clips.add("runLeaning", {
  loop: true, period: 14,
  tracks: {
    torsoPitch: [{ f: 0, v: 28 }], ...both("shoulderPitch", [{ f: 0, v: -40 }]), headPitch: [{ f: 0, v: -25 }],
    "L.hipPitch": [{ f: 0, v: 55 }, { f: 7, v: -55, ease: "sine" }, { f: 14, v: 55, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -55 }, { f: 7, v: 55, ease: "sine" }, { f: 14, v: -55, ease: "sine" }],
  },
});

// Govend, the Kurdish line dance: arms out and down to hold the neighbours' hands (stand dancers 5.6 studs apart),
// shoulders bounce, a step-step-kick pattern, the whole line dips together. One loop = 24 frames.
clips.add("govend", {
  loop: true, period: 24,
  tracks: {
    ...both("shoulderRoll", [{ f: 0, v: 58 }, { f: 6, v: 52, ease: "sine" }, { f: 12, v: 58, ease: "sine" }, { f: 18, v: 52, ease: "sine" }, { f: 24, v: 58, ease: "sine" }]),
    ...both("shoulderPitch", [{ f: 0, v: 12 }, { f: 6, v: 22, ease: "sine" }, { f: 12, v: 12, ease: "sine" }, { f: 18, v: 22, ease: "sine" }, { f: 24, v: 12, ease: "sine" }]),
    "R.hipPitch": [{ f: 0, v: 0 }, { f: 4, v: 18, ease: "sine" }, { f: 8, v: 0, ease: "sine" }, { f: 16, v: 0 }, { f: 19, v: 32, ease: "snap" }, { f: 24, v: 0, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 0 }, { f: 8, v: 0 }, { f: 12, v: 18, ease: "sine" }, { f: 16, v: 0, ease: "sine" }, { f: 24, v: 0 }],
    rootY: [{ f: 0, v: 0 }, { f: 3, v: -0.18, ease: "sine" }, { f: 6, v: 0, ease: "sine" }, { f: 9, v: -0.18, ease: "sine" }, { f: 12, v: 0, ease: "sine" }, { f: 15, v: -0.18, ease: "sine" }, { f: 18, v: 0.12, ease: "sine" }, { f: 24, v: 0, ease: "sine" }],
    headPitch: [{ f: 0, v: 0 }, { f: 18, v: -6, ease: "sine" }, { f: 24, v: 0, ease: "sine" }],
  },
});
// sitting on a stool whose seat is 1.5 studs high: thighs forward, shins hidden in the stool (the toy look)
clips.add("sit", { tracks: { ...both("hipPitch", [{ f: 0, v: 90 }]), rootY: [{ f: 0, v: -0.5 }] } });
// lifting a tea glass to the mouth and lowering it to the table
clips.add("sipTea", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 6, v: 110, ease: "smooth" }, { f: 22, v: 110 }, { f: 28, v: 55, ease: "smooth" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 6, v: -18, ease: "smooth" }], headPitch: [{ f: 0, v: 0 }, { f: 8, v: -12, ease: "smooth" }, { f: 22, v: -12 }, { f: 28, v: 0, ease: "smooth" }] } });
// setting the glass down hard: the arm drops onto the table and stays
clips.add("setDown", { tracks: { "R.shoulderPitch": [{ f: 0, v: 55 }, { f: 3, v: 40, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }] } });
// standing up straight, chest out (a big man rising from his stool)
clips.add("standTall", { tracks: { torsoPitch: [{ f: 0, v: 12 }, { f: 5, v: -6, ease: "backOut" }, { f: 9, v: -4 }], headPitch: [{ f: 0, v: 8 }, { f: 5, v: -4, ease: "backOut" }] } });
// pointing straight at the camera / someone in front
clips.add("pointAt", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 88, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: -6, ease: "snap" }] } });
// hand on the chest, a greeting
clips.add("handOnHeart", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 52, ease: "smooth" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -42, ease: "smooth" }], headPitch: [{ f: 0, v: 0 }, { f: 4, v: 10, ease: "smooth" }, { f: 12, v: 4, ease: "smooth" }] } });
// stroking a beard: hand under the chin
clips.add("strokeBeard", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 70, ease: "smooth" }, { f: 10, v: 64, ease: "sine" }, { f: 16, v: 70, ease: "sine" }, { f: 22, v: 64, ease: "sine" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -48, ease: "smooth" }] } });
// arms crossed in front: shy, waiting
clips.add("armsCrossed", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 48, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: -40, ease: "smooth" }]) } });

/** pose of a clip at local frame f (frames since the clip started). Pure and seekable. */
export const evalClip = (id: string, f: number): Pose => {
  const c = clips.get(id);
  const lf = c.loop && c.period ? ((f % c.period) + c.period) % c.period : f;
  const pose: Pose = {};
  for (const [name, keys] of Object.entries(c.tracks)) pose[name] = evalTrack(keys, lf);
  return pose;
};
