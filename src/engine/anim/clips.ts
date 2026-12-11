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
// bow: lean forward from the waist, head down, hands to the front; held until the next clip
clips.add("bow", {
  tracks: {
    torsoPitch: [{ f: 0, v: 0 }, { f: 6, v: 38, ease: "smooth" }], headPitch: [{ f: 0, v: 0 }, { f: 6, v: 18, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 6, v: 22, ease: "smooth" }]),
  },
});
// bowSneeze: a bow that snaps deeper on a sneeze (about frame 10) and bounces back to the bow
clips.add("bowSneeze", {
  tracks: {
    torsoPitch: [{ f: 0, v: 0 }, { f: 6, v: 34, ease: "smooth" }, { f: 9, v: 30 }, { f: 11, v: 52, ease: "snap" }, { f: 18, v: 36, ease: "settle" }],
    headPitch: [{ f: 0, v: 0 }, { f: 6, v: 15, ease: "smooth" }, { f: 9, v: -12, ease: "smooth" }, { f: 11, v: 28, ease: "snap" }, { f: 18, v: 18, ease: "settle" }],
    ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 6, v: 22, ease: "smooth" }, { f: 11, v: 40, ease: "snap" }, { f: 18, v: 24, ease: "settle" }]),
  },
});
// sneeze standing: head back on the breath in, then a sharp jerk forward
clips.add("sneeze", {
  tracks: {
    headPitch: [{ f: 0, v: 0 }, { f: 8, v: -22, ease: "smooth" }, { f: 10, v: 26, ease: "snap" }, { f: 18, v: 4, ease: "settle" }],
    torsoPitch: [{ f: 0, v: 0 }, { f: 8, v: -8, ease: "smooth" }, { f: 10, v: 22, ease: "snap" }, { f: 18, v: 3, ease: "settle" }],
    ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 10, v: 30, ease: "snap" }, { f: 18, v: 8, ease: "settle" }]),
  },
});
// liftHigh: both arms straight up, holding something over the head
clips.add("liftHigh", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 8, v: 170, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 8, v: 6, ease: "smooth" }]) } });
// walk, measured on the reference courier (ref 12.4-13.5 s): the swinging leg folds at the knee (shin trails back),
// the stance leg stays nearly straight, the body is lowest when both feet are down, the chest twists against the hips,
// the elbows stay a little bent and bend more on the forward swing. Period 20 frames = 2 steps.
const S = (a: number, b: number, c: number, d: number) => [{ f: 0, v: a }, { f: 5, v: b, ease: "sine" as const }, { f: 10, v: c, ease: "sine" as const }, { f: 15, v: d, ease: "sine" as const }, { f: 20, v: a, ease: "sine" as const }];
clips.add("walk", {
  loop: true, period: 20,
  tracks: {
    "L.shoulderPitch": S(-28, 0, 28, 0), "R.shoulderPitch": S(28, 0, -28, 0),
    "L.shoulderRoll": [{ f: 0, v: 5 }], "R.shoulderRoll": [{ f: 0, v: 5 }],
    "L.elbow": S(8, 14, 30, 14), "R.elbow": S(30, 14, 8, 14),
    "L.hipPitch": S(30, 0, -30, 0), "R.hipPitch": S(-30, 0, 30, 0),
    // L swings forward from f10 to f20: its knee folds most around f14; R from f0 to f10
    "L.knee": [{ f: 0, v: 6 }, { f: 4, v: 4, ease: "sine" }, { f: 10, v: 12, ease: "sine" }, { f: 14, v: 48, ease: "sine" }, { f: 18, v: 14, ease: "sine" }, { f: 20, v: 6, ease: "sine" }],
    "R.knee": [{ f: 0, v: 12 }, { f: 4, v: 48, ease: "sine" }, { f: 8, v: 14, ease: "sine" }, { f: 10, v: 6, ease: "sine" }, { f: 14, v: 4, ease: "sine" }, { f: 20, v: 12, ease: "sine" }],
    rootY: S(-0.2, 0.02, -0.2, 0.02),
    torsoYaw: S(7, 0, -7, 0), headYaw: S(-3, 0, 3, 0),
    bodyRoll: S(0, -2.2, 0, 2.2), torsoPitch: [{ f: 0, v: 3 }],
  },
});
// creepWalk: a slow, hunched stalk for a creature: chest bent forward, head hanging, long arms swinging loose ahead of
// the body, knees never straight, a heavy dip on each step
clips.add("creepWalk", {
  loop: true, period: 32,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 8 }, { f: 16, v: 34, ease: "sine" }, { f: 32, v: 8, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 34 }, { f: 16, v: 8, ease: "sine" }, { f: 32, v: 34, ease: "sine" }],
    "L.shoulderRoll": [{ f: 0, v: 4 }], "R.shoulderRoll": [{ f: 0, v: 4 }],
    "L.elbow": [{ f: 0, v: 10 }, { f: 16, v: 24, ease: "sine" }, { f: 32, v: 10, ease: "sine" }],
    "R.elbow": [{ f: 0, v: 24 }, { f: 16, v: 10, ease: "sine" }, { f: 32, v: 24, ease: "sine" }],
    "L.hipPitch": [{ f: 0, v: 24 }, { f: 16, v: -18, ease: "sine" }, { f: 32, v: 24, ease: "sine" }],
    "R.hipPitch": [{ f: 0, v: -18 }, { f: 16, v: 24, ease: "sine" }, { f: 32, v: -18, ease: "sine" }],
    "L.knee": [{ f: 0, v: 14 }, { f: 6, v: 12, ease: "sine" }, { f: 16, v: 20, ease: "sine" }, { f: 23, v: 52, ease: "sine" }, { f: 29, v: 18, ease: "sine" }, { f: 32, v: 14, ease: "sine" }],
    "R.knee": [{ f: 0, v: 20 }, { f: 7, v: 52, ease: "sine" }, { f: 13, v: 18, ease: "sine" }, { f: 16, v: 14, ease: "sine" }, { f: 22, v: 12, ease: "sine" }, { f: 32, v: 20, ease: "sine" }],
    rootY: [{ f: 0, v: -0.3 }, { f: 8, v: -0.05, ease: "sine" }, { f: 16, v: -0.3, ease: "sine" }, { f: 24, v: -0.05, ease: "sine" }, { f: 32, v: -0.3, ease: "sine" }],
    chestPitch: [{ f: 0, v: 24 }], headPitch: [{ f: 0, v: -8 }, { f: 16, v: -2, ease: "sine" }, { f: 32, v: -8, ease: "sine" }],
    torsoYaw: [{ f: 0, v: 5 }, { f: 16, v: -5, ease: "sine" }, { f: 32, v: 5, ease: "sine" }],
    headYaw: [{ f: 0, v: -6 }, { f: 16, v: 6, ease: "sine" }, { f: 32, v: -6, ease: "sine" }],
    bodyRoll: [{ f: 0, v: 3 }, { f: 16, v: -3, ease: "sine" }, { f: 32, v: 3, ease: "sine" }],
  },
});
// leanOver: folds slowly at the waist over someone's face, head tipped back up to stay face to face, hands reaching low
clips.add("leanOver", {
  tracks: {
    chestPitch: [{ f: 0, v: 20 }, { f: 22, v: 72, ease: "smooth" }, { f: 60, v: 76, ease: "sine" }],
    headPitch: [{ f: 0, v: -5 }, { f: 22, v: -52, ease: "smooth" }, { f: 60, v: -56, ease: "sine" }],
    headRoll: [{ f: 0, v: 0 }, { f: 30, v: 10, ease: "smooth" }, { f: 70, v: 14, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: 10 }, { f: 22, v: 58, ease: "smooth" }], "R.shoulderPitch": [{ f: 0, v: 10 }, { f: 22, v: 64, ease: "smooth" }],
    "L.shoulderRoll": [{ f: 0, v: 6 }, { f: 22, v: 16, ease: "smooth" }], "R.shoulderRoll": [{ f: 0, v: 6 }, { f: 22, v: 16, ease: "smooth" }],
    "L.elbow": [{ f: 0, v: 10 }, { f: 22, v: 30, ease: "smooth" }], "R.elbow": [{ f: 0, v: 10 }, { f: 22, v: 36, ease: "smooth" }],
    "L.knee": [{ f: 0, v: 10 }, { f: 22, v: 22, ease: "smooth" }], "R.knee": [{ f: 0, v: 10 }, { f: 22, v: 22, ease: "smooth" }],
    "L.hipPitch": [{ f: 0, v: 0 }, { f: 22, v: -10, ease: "smooth" }], "R.hipPitch": [{ f: 0, v: 0 }, { f: 22, v: -10, ease: "smooth" }],
    rootY: [{ f: 0, v: 0 }, { f: 22, v: -0.35, ease: "smooth" }],
  },
});
// standStill for a creature: hunched, swaying a little, head tilting
clips.add("creepIdle", {
  loop: true, period: 90,
  tracks: {
    chestPitch: [{ f: 0, v: 18 }, { f: 45, v: 22, ease: "sine" }, { f: 90, v: 18, ease: "sine" }],
    headPitch: [{ f: 0, v: -8 }], headRoll: [{ f: 0, v: -8 }, { f: 45, v: 10, ease: "sine" }, { f: 90, v: -8, ease: "sine" }],
    "L.shoulderPitch": [{ f: 0, v: 14 }], "R.shoulderPitch": [{ f: 0, v: 20 }], "L.elbow": [{ f: 0, v: 14 }], "R.elbow": [{ f: 0, v: 18 }],
    "L.knee": [{ f: 0, v: 14 }], "R.knee": [{ f: 0, v: 14 }], "L.hipPitch": [{ f: 0, v: 4 }], "R.hipPitch": [{ f: 0, v: 4 }],
    rootY: [{ f: 0, v: -0.18 }], bodyRoll: [{ f: 0, v: 2 }, { f: 45, v: -2, ease: "sine" }, { f: 90, v: 2, ease: "sine" }],
  },
});
// run: arms pumping with bent elbows, high knee fold, a strong bob and lean
const R7 = (a: number, b: number, c: number, d: number) => [{ f: 0, v: a }, { f: 3.5, v: b, ease: "sine" as const }, { f: 7, v: c, ease: "sine" as const }, { f: 10.5, v: d, ease: "sine" as const }, { f: 14, v: a, ease: "sine" as const }];
clips.add("runLeaning", {
  loop: true, period: 14,
  tracks: {
    torsoPitch: [{ f: 0, v: 18 }], headPitch: [{ f: 0, v: -14 }],
    "L.shoulderPitch": R7(-45, 0, 50, 0), "R.shoulderPitch": R7(50, 0, -45, 0),
    "L.elbow": [{ f: 0, v: 70 }], "R.elbow": [{ f: 0, v: 70 }],
    "L.hipPitch": R7(50, 0, -40, 0), "R.hipPitch": R7(-40, 0, 50, 0),
    "L.knee": [{ f: 0, v: 20 }, { f: 3, v: 10, ease: "sine" }, { f: 7, v: 30, ease: "sine" }, { f: 10, v: 95, ease: "sine" }, { f: 14, v: 20, ease: "sine" }],
    "R.knee": [{ f: 0, v: 30 }, { f: 3, v: 95, ease: "sine" }, { f: 7, v: 20, ease: "sine" }, { f: 10, v: 10, ease: "sine" }, { f: 14, v: 30, ease: "sine" }],
    rootY: R7(-0.15, 0.25, -0.15, 0.25), torsoYaw: R7(10, 0, -10, 0),
  },
});
// sit on a seat about 1.1 studs high (the shins hang a little, as Roblox avatars do) (a bench, a school chair): thighs forward, shins down, hands on the knees
clips.add("sit", {
  tracks: {
    ...both("hipPitch", [{ f: 0, v: 0 }, { f: 8, v: 90, ease: "smooth" }]), ...both("knee", [{ f: 0, v: 0 }, { f: 8, v: 90, ease: "smooth" }]),
    rootY: [{ f: 0, v: 0 }, { f: 8, v: -0.45, ease: "smooth" }],
    ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 8, v: 35, ease: "smooth" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 8, v: 40, ease: "smooth" }]),
  },
});
// breathing idle: a slow rise of the chest, arms relaxed with a little bend; loops
clips.add("idle", {
  loop: true, period: 90,
  tracks: {
    chestPitch: [{ f: 0, v: 0 }, { f: 45, v: -1.5, ease: "sine" }, { f: 90, v: 0, ease: "sine" }],
    ...both("elbow", [{ f: 0, v: 6 }, { f: 45, v: 9, ease: "sine" }, { f: 90, v: 6, ease: "sine" }]),
    ...both("shoulderRoll", [{ f: 0, v: 3 }]), headPitch: [{ f: 0, v: 0 }, { f: 45, v: 1.5, ease: "sine" }, { f: 90, v: 0, ease: "sine" }],
  },
});
// look back over the left shoulder (head and chest turn), shoulders drawn up a little; held
clips.add("lookBack", {
  tracks: {
    headYaw: [{ f: 0, v: 0 }, { f: 5, v: 75, ease: "snap" }], torsoYaw: [{ f: 0, v: 0 }, { f: 6, v: 28, ease: "snap" }],
    ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 5, v: 12, ease: "snap" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 5, v: 25, ease: "snap" }]),
    ...both("knee", [{ f: 0, v: 0 }, { f: 5, v: 12, ease: "snap" }]), rootY: [{ f: 0, v: 0 }, { f: 5, v: -0.12, ease: "snap" }],
  },
});
// flinch: a quick duck on an impact (the ground shakes), then back up a little
clips.add("flinch", {
  tracks: {
    rootY: [{ f: 0, v: 0 }, { f: 2, v: -0.35, ease: "snap" }, { f: 8, v: -0.1, ease: "settle" }],
    ...both("knee", [{ f: 0, v: 0 }, { f: 2, v: 30, ease: "snap" }, { f: 8, v: 10, ease: "settle" }]),
    ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 30, ease: "snap" }, { f: 8, v: 15, ease: "settle" }]),
    ...both("elbow", [{ f: 0, v: 0 }, { f: 2, v: 50, ease: "snap" }, { f: 8, v: 30, ease: "settle" }]),
  },
});
// hold a small animal against the chest: forearms forward and in, like a cradle
clips.add("hold", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 5, v: 30, ease: "smooth" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 5, v: 72, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 5, v: -12, ease: "smooth" }]) } });
// crouch low to look under something (a car, a bench): knees bent, body forward, head down
clips.add("crouchLook", { tracks: { rootY: [{ f: 0, v: 0 }, { f: 6, v: -1.3, ease: "smooth" }], chestPitch: [{ f: 0, v: 0 }, { f: 6, v: 38, ease: "smooth" }], ...both("hipPitch", [{ f: 0, v: 0 }, { f: 6, v: 70, ease: "smooth" }]), ...both("knee", [{ f: 0, v: 0 }, { f: 6, v: 120, ease: "smooth" }]), ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 6, v: 55, ease: "smooth" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 6, v: 30, ease: "smooth" }]), headPitch: [{ f: 0, v: 0 }, { f: 6, v: -25, ease: "smooth" }] } });
// carry a box in front of the chest with both hands (the reference courier)
clips.add("carry", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 5, v: 40, ease: "smooth" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 5, v: 55, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 5, v: 8, ease: "smooth" }]) } });

/** pose of a clip at local frame f (frames since the clip started). Pure and seekable. */
export const evalClip = (id: string, f: number): Pose => {
  const c = clips.get(id);
  const lf = c.loop && c.period ? ((f % c.period) + c.period) % c.period : f;
  const pose: Pose = {};
  for (const [name, keys] of Object.entries(c.tracks)) pose[name] = evalTrack(keys, lf);
  return pose;
};
