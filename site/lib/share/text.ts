import type { Lang } from "@/lib/copy";
import type { Route } from "@/lib/links";
import { WORDS } from "@/lib/words";

export type ShareText = { section: string | null };

/** The words on the share picture of a page, besides the name. */
export function shareText(route: Route): ShareText {
  return { section: route === "home" ? null : "Benchmarks" };
}

/** What a person who cannot see the picture would be told. */
export function shareAlt(route: Route, lang: Lang): string {
  if (route === "benchmarks") return "Airflow benchmarks.";

  return `Airflow. ${WORDS[lang].headline.join(" ")}`;
}
