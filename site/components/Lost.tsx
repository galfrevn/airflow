import { Cloud } from "@/components/Cloud";
import { Ink } from "@/components/Ink";
import { Nav } from "@/components/Nav";
import { Painted } from "@/components/Painted";
import type { Lang } from "@/lib/copy";
import { pathOf } from "@/lib/links";
import { LOST_WORDS } from "@/lib/lostwords";
import { WORDS } from "@/lib/words";
import "@/app/lost.css";

/** The page for an address that does not exist, in the language of the part of the site it was asked in. */
export function Lost({ lang }: { lang: Lang }) {
  const words = WORDS[lang];
  const lost = LOST_WORDS[lang];
  return (
    <div className="sheet">
      <Ink />
      <header className="hero lost">
        <div className="sky" aria-hidden="true">
          <span className="stars-far" />
          <Painted name="drift-b" className="drift-far" />
          <Painted name="drift-a" className="drift-near" />
        </div>
        <Nav words={words.nav} lang={lang} route="home" />
        <main className="pitch">
          <Cloud className="lost-cloud" />
          <h1>{lost.title}</h1>
          <p className="summary">{lost.body}</p>
          <div className="download-row lost-links">
            <a className="start" href={pathOf("home", lang)}>{lost.home}</a>
            <a className="lost-link" href={pathOf("benchmarks", lang)}>{lost.benchmarks}</a>
          </div>
        </main>
        <Painted name="bank" className="bank" />
      </header>
    </div>
  );
}
