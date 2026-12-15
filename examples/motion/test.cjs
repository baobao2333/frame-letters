const assert = require("node:assert/strict");
const test = require("node:test");

test("a ticket lands once, even across reverse and isolated seeks", () => {
  const { createTransfer } = require("./transfer.cjs");
  const take = () => createTransfer("M220 200 C385 43 790 440 935 310", 1, 3);
  const sample = take();
  const frames = Array.from({ length: 120 }, (_, f) => sample(f / 30));
  assert.equal(frames[29].owner, "sender");
  assert.equal(frames[30].owner, "in-flight");
  assert.equal(frames[89].owner, "in-flight");
  assert.equal(frames[90].owner, "receiver");
  assert.equal(frames[0].x, 220);
  assert.ok(frames[60].x > 220 && frames[60].x < 935);
  assert.equal(frames[119].x, 935);
  for (let i = 119; i >= 0; i--) {
    const j = (i * 73 + 55) % 120;
    assert.deepEqual(sample(i / 30), frames[i]);
    assert.deepEqual(sample(j / 30), frames[j]);
    assert.deepEqual(take()(i / 30), frames[i]);
  }
});

test("a camera holds, cuts on the beat and returns to the same pose", () => {
  const { PerspectiveCamera } = require("three");
  const { createCameraTrack } = require("./camera.cjs");
  const dock = { eye: [0, 2, 6], target: [0, 1, 0], fov: 40 };
  const wake = { eye: [3, 2, 6], target: [2, 1, 0], fov: 34 };
  const pose = createCameraTrack([
    { beat: 0, duration: 3, from: dock, to: wake },
    { beat: 4, duration: 2, from: dock, to: dock },
  ]);
  for (const aspect of [16 / 9, 9 / 16]) {
    const camera = new PerspectiveCamera(40, aspect);
    const at = beat => {
      const shot = pose(camera, beat);
      const values = [...camera.matrixWorld.elements, ...camera.projectionMatrix.elements];
      assert.ok(values.every(Number.isFinite));
      return { shot, values };
    };
    const initial = at(0);
    const moving = at(1.5);
    assert.equal(camera.position.x, 1.5);
    assert.deepEqual(at(3), at(3.99));
    assert.equal(at(4).shot, 1);
    assert.deepEqual(at(8).values, initial.values);
    assert.deepEqual(at(1.5), moving);
  }
});
