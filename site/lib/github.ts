import { RELEASES_URL, REPO_URL } from "./links.ts";

const REPOSITORY_API = "https://api.github.com/repos/galfrevn/airflow";
const TIMEOUT_IN_MILLISECONDS = 4000;
const HOUR_IN_SECONDS = 3600;
const FIVE_MINUTES_IN_SECONDS = 300;
const LATEST_TAG = /\/releases\/tag\/v(\d+\.\d+\.\d+)$/;
const VERSION_TAG = /^v(\d+\.\d+\.\d+)$/;

/** Ask GitHub from the server, so visitors ask it for nothing; null when it does not answer. */
async function ask(path: string, seconds: number): Promise<unknown> {
  const response = await fetch(`${REPOSITORY_API}${path}`, { signal: AbortSignal.timeout(TIMEOUT_IN_MILLISECONDS), next: { revalidate: seconds } }).catch(() => null);
  return response?.ok ? response.json() : null;
}

function field(body: unknown, name: string): unknown {
  return typeof body === "object" && body !== null ? (body as Record<string, unknown>)[name] : undefined;
}

/** How many people starred the repository, or null when it is not known. */
export async function readStars(): Promise<number | null> {
  const stars = field(await ask("", HOUR_IN_SECONDS), "stargazers_count");
  return typeof stars === "number" ? stars : null;
}

/** The version of the release marked as latest. GitHub answers with a redirect to its tag, which has no hourly limit. */
async function readReleased(): Promise<string | null> {
  const response = await fetch(RELEASES_URL, { redirect: "manual", signal: AbortSignal.timeout(TIMEOUT_IN_MILLISECONDS), next: { revalidate: FIVE_MINUTES_IN_SECONDS } }).catch(() => null);
  return LATEST_TAG.exec(response?.headers.get("location") ?? "")?.[1] ?? null;
}

async function readTagged(): Promise<string | null> {
  const tags = await ask("/tags", FIVE_MINUTES_IN_SECONDS);
  const names = Array.isArray(tags) ? tags.map((tag) => VERSION_TAG.exec(String(field(tag, "name")))?.[1]) : [];
  return names.find((name) => name !== undefined) ?? null;
}

/** The version to show: the latest release, or the last one tagged while none is public. */
export async function readVersion(): Promise<string | null> {
  return (await readReleased()) ?? readTagged();
}

/** Where the newest disk image is, or the page of the releases while none is public. */
export async function readInstaller(): Promise<string> {
  const version = await readReleased();
  return version ? `${REPO_URL}/releases/download/v${version}/Airflow-${version}.dmg` : RELEASES_URL;
}
