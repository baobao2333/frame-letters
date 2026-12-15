// Each shot owns its endpoints. Adjacent shots can cut without interpolating across the cut.
const { Vector3 } = require("three");

function createCameraTrack(shots) {
  if (!shots.length || shots.some((s, i) => !Number.isFinite(s.beat) ||
      (i > 0 && s.beat <= shots[i - 1].beat))) {
    throw new RangeError("Supply shots in strictly increasing beat order.");
  }
  if (shots.some(s => !Number.isFinite(s.duration) || s.duration <= 0)) {
    throw new RangeError("Each camera move needs a positive duration in beats.");
  }
  const target = new Vector3();
  const finish = new Vector3();
  return function pose(camera, beat) {
    let i = 0;
    while (i + 1 < shots.length && beat >= shots[i + 1].beat) i++;
    const { from, to, duration, beat: start } = shots[i];
    const u = Math.max(0, Math.min(1, (beat - start) / duration));
    const t = u * u * (3 - 2 * u);
    camera.position.fromArray(from.eye).lerp(finish.fromArray(to.eye), t);
    target.fromArray(from.target).lerp(finish.fromArray(to.target), t);
    camera.fov = from.fov + (to.fov - from.fov) * t;
    camera.lookAt(target);
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    return i;
  };
}

module.exports = { createCameraTrack };
