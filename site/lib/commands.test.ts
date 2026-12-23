import assert from "node:assert/strict";
import { test } from "node:test";

import { parse } from "./commands.ts";

test("parse reads English commands", () => {
  assert.deepEqual(parse("make it blue"), [{ kind: "color", color: "blue" }]);
  assert.deepEqual(parse("dark mode"), [{ kind: "theme", dark: true }]);
  assert.deepEqual(parse("delete the tree"), [{ kind: "hide", part: "tree" }]);
  assert.deepEqual(parse("show the benchmarks"), [{ kind: "show", part: "benchmarks" }]);
  assert.deepEqual(parse("add a note saying hello"), [{ kind: "note", text: "hello" }]);
  assert.deepEqual(parse("free fall"), [{ kind: "fall" }]);
  assert.deepEqual(parse("undo"), [{ kind: "undo" }]);
  assert.deepEqual(parse("make it red and then add a cloud"), [{ kind: "color", color: "red" }, { kind: "cloud" }]);
});

test("parse reads Spanish commands, voseo and infinitive", () => {
  assert.deepEqual(parse("Hacelo azul"), [{ kind: "color", color: "blue" }]);
  assert.deepEqual(parse("Modo oscuro"), [{ kind: "theme", dark: true }]);
  assert.deepEqual(parse("Borra el árbol"), [{ kind: "hide", part: "tree" }]);
  assert.deepEqual(parse("Mostrá los benchmarks"), [{ kind: "show", part: "benchmarks" }]);
  assert.deepEqual(parse("que diga hola"), [{ kind: "note", text: "hola" }]);
  assert.deepEqual(parse("Caída libre"), [{ kind: "fall" }]);
  assert.deepEqual(parse("Deshacé eso"), [{ kind: "undo" }]);
  assert.deepEqual(parse("Silenciá el sonido"), [{ kind: "sound", on: false }]);
  assert.deepEqual(parse("Anda al pie"), [{ kind: "go", to: "footer" }]);
  assert.deepEqual(parse("Agregá una nube"), [{ kind: "cloud" }]);
});

test("parse returns nothing for sentences that are not commands", () => {
  assert.deepEqual(parse(""), []);
  assert.deepEqual(parse("Hello, how are you today?"), []);
  assert.deepEqual(parse("say hello"), []);
  assert.deepEqual(parse("Lights are on"), []);
  assert.deepEqual(parse("What is the weather like?"), []);
  assert.deepEqual(parse("Muestra el clima"), []);
  assert.deepEqual(parse("Ponete el sonido"), []);
  assert.deepEqual(parse("Tengo una reunión a las ocho"), []);
  assert.deepEqual(parse("No quiero que se borre nada"), []);
  assert.deepEqual(parse("dime la hora"), []);
});
