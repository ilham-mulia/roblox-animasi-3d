// Hosts the engine inside a Remotion composition.
//   - a hidden GL canvas (supersampled) that the engine draws into;
//   - a visible 2D canvas at output size that receives the result.
// Motion blur: the engine is drawn at N sub-frame times and the 2D canvas keeps their running average, which gives
// the stepped multi-sample smear measured on the reference. Supersampling: the 2D copy downsamples the GL canvas.
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Engine } from "../engine/Engine";
import "../engine/programs";
import { modelNames, preloadModels } from "../engine/core/models";

export const CanvasHost: React.FC<{ program: string; props?: Record<string, unknown>; scale?: number }> = ({ program, props, scale = 2 }) => {
  // the engine counts in 30 fps story frames: at 60 fps every output frame is half a story frame
  const { width, height, fps } = useVideoConfig();
  const k30 = 30 / fps, frame = useCurrentFrame() * k30;
  const glCanvas = useRef<HTMLCanvasElement | null>(null);
  const out = useRef<HTMLCanvasElement>(null);
  const engine = useRef<Engine | null>(null);
  const [info, setInfo] = useState("");

  // GLB models must be in memory before any shot is built (builders are synchronous)
  const [ready, setReady] = useState(false);
  const [hold] = useState(() => delayRender("models"));
  const released = useRef(false);
  useEffect(() => {
    preloadModels(modelNames(props), (n) => staticFile(`models/${n}.glb`))
      .then(() => setReady(true))   // the hold is released after the first frame is drawn
      .catch((err) => cancelRender(err));
  }, []);
  useEffect(() => {
    if (!ready) return;   // programs may build avatars with accessories right away: wait for the models
    const c = document.createElement("canvas");
    glCanvas.current = c;
    const e = new Engine(c, width, height, program, props ?? {}, scale);
    engine.current = e;
    const s = `GL renderer: ${e.info.renderer} | webgl2: ${e.info.webgl2}`;
    console.log("[engine] " + s);
    if (/swiftshader|llvmpipe|software/i.test(e.info.renderer)) console.error("[engine] SOFTWARE RENDERER in use");
    setInfo(s);
    return () => { e.dispose(); engine.current = null; };
  }, [width, height, program, scale, ready]);

  useLayoutEffect(() => {
    const e = engine.current, g = out.current?.getContext("2d");
    if (!ready || !e || !g || !glCanvas.current) return;
    const h = delayRender(`frame ${frame}`);
    const n = e.samples(frame);
    g.imageSmoothingEnabled = true;
    g.imageSmoothingQuality = "high";
    for (let j = 0; j < n; j++) {
      // exposure covers the interval that ends at this frame: (frame - k30, frame]
      e.renderFrame(n === 1 ? frame : frame - k30 + ((j + 1) / n) * k30);
      g.globalAlpha = 1 / (j + 1); // running average of the samples
      g.drawImage(glCanvas.current, 0, 0, width, height);
    }
    g.globalAlpha = 1;
    continueRender(h);
    if (!released.current) { released.current = true; continueRender(hold); }
  }, [frame, info, ready]);

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <canvas ref={out} width={width} height={height} style={{ width, height }} data-gl={info} />
    </AbsoluteFill>
  );
};
