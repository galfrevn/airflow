import assert from "node:assert/strict";
import { afterEach, test } from "node:test";

import { readInstaller, readVersion } from "./github.ts";

const REPOSITORY = "https://github.com/galfrevn/airflow";
const LATEST_RELEASE = `${REPOSITORY}/releases/latest`;
const TAG_LOCATION = `${REPOSITORY}/releases/tag/v1.2.3`;
const REPOSITORY_API = "https://api.github.com/repos/galfrevn/airflow";
const realFetch = globalThis.fetch;

afterEach(() => {
  globalThis.fetch = realFetch;
});

function fakeFetch(answer: (url: string) => Response): void {
  globalThis.fetch = async (input) => answer(String(input));
}

function redirectTo(location: string): Response {
  return new Response(null, { status: 302, headers: { location } });
}

function json(body: unknown): Response {
  return Response.json(body);
}

const NO_ANSWER = async (): Promise<Response> => {
  throw new TypeError("fetch failed");
};

test("readVersion reads the version of the latest release", async () => {
  fakeFetch((url) => (url === LATEST_RELEASE ? redirectTo(TAG_LOCATION) : json([])));
  assert.equal(await readVersion(), "1.2.3");
});

test("readVersion falls back to the last tag while no release is public", async () => {
  fakeFetch((url) => (url.startsWith(REPOSITORY_API) ? json([{ name: "v1.2.0" }, { name: "v1.1.0" }]) : new Response(null, { status: 404 })));
  assert.equal(await readVersion(), "1.2.0");
});

test("readVersion is null when GitHub does not answer", async () => {
  globalThis.fetch = NO_ANSWER;
  assert.equal(await readVersion(), null);
});

test("readInstaller points to the disk image of the latest release", async () => {
  fakeFetch((url) => (url === LATEST_RELEASE ? redirectTo(TAG_LOCATION) : json([])));
  assert.equal(await readInstaller(), `${REPOSITORY}/releases/download/v1.2.3/Airflow-1.2.3.dmg`);
});

test("readInstaller points to the releases page while no release is public", async () => {
  fakeFetch(() => new Response(null, { status: 404 }));
  assert.equal(await readInstaller(), LATEST_RELEASE);
});

test("readInstaller points to the releases page when GitHub does not answer", async () => {
  globalThis.fetch = NO_ANSWER;
  assert.equal(await readInstaller(), LATEST_RELEASE);
});
