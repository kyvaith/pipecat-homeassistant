const assert = require("node:assert/strict");
const { webcrypto } = require("node:crypto");
const { test } = require("node:test");

test("clicking palette steps out of order builds a valid pipeline", async () => {
  const { runtimeStepOrder, defaultInsertIndex } = await import("../addons/pipecat_assist/ui-src/src/step-order.mjs");
  const steps = [{ kind: "transport" }, { kind: "llm" }, { kind: "output" }];
  for (const kind of ["tools", "tts", "vad", "web_search", "memory", "stt", "flow"]) {
    steps.splice(defaultInsertIndex(steps, kind), 0, { kind });
  }
  assert.deepEqual(steps.map(step => step.kind), runtimeStepOrder);
  assert.equal(defaultInsertIndex(steps, "unknown"), steps.length);
  assert.equal(defaultInsertIndex([], "llm"), 0);
});

test("editor IDs work over HTTP without crypto.randomUUID", async () => {
  const { createId } = await import("../addons/pipecat_assist/ui-src/src/id.mjs");
  const insecureCrypto = { getRandomValues: webcrypto.getRandomValues.bind(webcrypto) };
  const ids = Array.from({ length: 10 }, () => createId(insecureCrypto));
  assert.equal(new Set(ids).size, ids.length);
  for (const id of ids) {
    assert.match(id, /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
  }
});
