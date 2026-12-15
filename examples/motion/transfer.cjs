// Sample a prop passing between two hands in the same coordinate system.
const { gsap } = require("gsap");
const { MotionPathPlugin } = require("gsap/dist/MotionPathPlugin");

function createTransfer(path, start, end) {
  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) {
    throw new RangeError("The handoff must have positive duration.");
  }
  const curve = MotionPathPlugin.stringToRawPath(path);
  MotionPathPlugin.cacheRawPathMeasurements(curve);
  const state = { progress: 0 };
  const timeline = gsap.timeline({ paused: true });
  timeline.to(state, { progress: 1, duration: end - start, ease: "power1.inOut" });

  return function sample(seconds) {
    timeline.seek(Math.max(0, Math.min(seconds, end) - start), true);
    const { x, y, angle } = MotionPathPlugin.getPositionOnPath(curve, state.progress, true);
    // A cut can start after arrival without ever evaluating the preceding frames.
    const owner = seconds < start ? "sender" : seconds < end ? "in-flight" : "receiver";
    return { owner, x, y, angle };
  };
}

module.exports = { createTransfer };
