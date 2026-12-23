import { Appearance } from "@/components/Appearance";
import { Cloud } from "@/components/Cloud";
import { Stars } from "@/components/Stars";
import type { Lang } from "@/lib/copy";
import { readStars } from "@/lib/github";
import { pathOf, type Route } from "@/lib/links";
import type { NavWords } from "@/lib/words";

/** The top of every page: the mark, the benchmarks and the stars of the repository. */
export async function Nav({ words, lang, route }: { words: NavWords; lang: Lang; route: Route }) {
  const stars = await readStars();

  return (
    <nav className="nav" aria-label="Airflow">
      <a className="brand" href={pathOf("home", lang)} data-part="logo">
        <Cloud className="brand-cloud" />
        Airflow
      </a>
      <span className="nav-links">
        <a href={pathOf("benchmarks", lang)} aria-current={route === "benchmarks" ? "page" : undefined}>{words.benchmarks}</a>
        <Stars count={stars} label={words.stars} />
        <Appearance label={words.appearance} />
      </span>
    </nav>
  );
}
