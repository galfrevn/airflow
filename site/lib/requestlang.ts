import type { Lang } from "@/lib/copy";

/** The request header that tells the language of the part of the site an address belongs to. */
export const LANG_HEADER = "x-airflow-lang";

/** The language of an address: Spanish under `/es/`, English everywhere else. */
export function langOfPath(pathname: string): Lang {
  return pathname === "/es" || pathname.startsWith("/es/") ? "es" : "en";
}
