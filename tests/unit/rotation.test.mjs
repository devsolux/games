import { test } from "node:test";
import assert from "node:assert/strict";
import { advance } from "../../src/rotation.ts";

test("rotation uses elapsed engine time", () => {
  const one = advance(0, 1, 1);
  let many = 0;
  for (let i = 0; i < 60; i++) many = advance(many, 1, 1 / 60);
  assert.ok(Math.abs(one - many) < 1e-12);
  assert.equal(one, 1);
});
test("stopped and reversed movement stay bounded", () => {
  assert.equal(advance(1, 0, 3), 1);
  assert.equal(advance(0, -1, 1), 2 * Math.PI - 1);
  assert.ok(Math.abs(advance(6, 2, 1) - (8 - 2 * Math.PI)) < 1e-12);
});
