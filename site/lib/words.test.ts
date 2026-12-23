import assert from "node:assert/strict";
import { test } from "node:test";

import { WORDS } from "./words.ts";

function pathsOf(value: unknown, path = ""): string[] {
  if (typeof value !== "object" || value === null) return [path];
  return Object.entries(value).flatMap(([key, child]) => pathsOf(child, `${path}.${key}`));
}

test("en and es have the same keys and array lengths", () => {
  assert.deepEqual(pathsOf(WORDS.es).sort(), pathsOf(WORDS.en).sort());
});
