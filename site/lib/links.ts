import type { Metadata } from "next";
import type { Lang } from "@/lib/copy";

/** Where the site lives. */
export const SITE_URL = "https://www.airflow.computer";

/** GitHub repository. */
export const REPO_URL = "https://github.com/galfrevn/airflow";

/** The newest release, with its installer. */
export const RELEASES_URL = `${REPO_URL}/releases/latest`;

/** Every benchmark run, with its cost and conditions. */
export const NUMBERS_URL = `${REPO_URL}/blob/main/documentation/BENCHMARKS.md`;

/** The license of the code, Apache 2.0. */
export const LICENSE_URL = "https://www.apache.org/licenses/LICENSE-2.0";

/** Who makes it, on X. */
export const MAKER_URL = "https://x.com/galfrevn";

/** Our own address for the newest installer. */
export const DOWNLOAD_PATH = "/download/";

export type Route = "home" | "benchmarks";

export const ROUTES: Route[] = ["home", "benchmarks"];
export const LANGUAGES: Lang[] = ["en", "es"];

const PATHS: Record<Lang, Record<Route, string>> = {
  en: { home: "/", benchmarks: "/benchmarks/" },
  es: { home: "/es/", benchmarks: "/es/benchmarks/" },
};

/** Where a page of the site lives in one language. */
export function pathOf(route: Route, lang: Lang): string {
  return PATHS[lang][route];
}

/** The full address of a page of the site in one language. */
export function addressOf(route: Route, lang: Lang): string {
  return `${SITE_URL}${pathOf(route, lang)}`;
}

/** Every language version of a page, with English for visitors of any other language. */
export function languagesOf(route: Route): Record<Lang | "x-default", string> {
  return { en: addressOf(route, "en"), es: addressOf(route, "es"), "x-default": addressOf(route, "en") };
}

/** The canonical address of a page and its translations, for the head of the page. */
export function alternatesOf(route: Route, lang: Lang): NonNullable<Metadata["alternates"]> {
  return { canonical: addressOf(route, lang), languages: languagesOf(route) };
}
