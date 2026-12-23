import { Builder } from "@/components/Builder";
import { Ink } from "@/components/Ink";
import { Mascot } from "@/components/eggs/Mascot";
import { Moon } from "@/components/eggs/Moon";
import { Tree } from "@/components/eggs/Tree";
import { Download } from "@/components/Download";
import { Focus } from "@/components/Focus";
import { Foot } from "@/components/Foot";
import { Cloud } from "@/components/Cloud";
import { Nav } from "@/components/Nav";
import { Painted } from "@/components/Painted";
import { Prompt } from "@/components/Prompt";
import { Screen } from "@/components/Screen";
import { Structured } from "@/components/Structured";
import { Show } from "@/components/show/Show";
import { COPY, type Lang } from "@/lib/copy";
import { readVersion } from "@/lib/github";
import { describeApplication } from "@/lib/structured";
import { WORDS } from "@/lib/words";

export async function Page({ lang }: { lang: Lang }) {
  const words = WORDS[lang];
  const version = await readVersion();
  return (
    <div className="sheet">
      <Structured data={describeApplication(lang, version)} />
      <Ink />
      <Builder done={words.build.done} />
      <header className="hero">
        <div className="sky" aria-hidden="true">
          <span className="stars-far" />
          <Painted name="drift-b" className="drift-far" />
          <Painted name="drift-a" className="drift-near" />
          <Painted name="tower" className="tower" />
        </div>
        <Moon label={words.eggs.moon} />
        <Nav words={words.nav} lang={lang} route="home" />
        <div className="pitch">
          <h1 data-part="lead">
            <span className="line" data-build="type" data-label={words.build.title}>{words.headline[0]}</span>
            <br />
            <span className="line" data-build="type" data-label={words.build.title}>{words.headline[1]}</span>
          </h1>
          <p className="summary" data-build="place" data-label={words.build.text}>{words.summary}</p>
          <div data-build="place" data-label={words.build.button}><Download words={words.download} /></div>
        </div>
        <div className="stage-front">
          <div data-build="drag" data-label={words.build.window}><Screen script={words.script} panel={words.panel} /></div>
          <div className="mascot" data-build="drag" data-label={words.build.cloud}><Mascot label={words.eggs.cloud} /></div>
        </div>
        <Painted name="bank" className="bank" />
      </header>

      <main>
        <section className="talk" data-part="talk" aria-labelledby="talk-title">
          <div className="talk-sky" data-part="clouds" aria-hidden="true">
            <Cloud className="drift drift-left" />
            <Cloud className="drift drift-right" />
          </div>
          <h2 id="talk-title"><span className="line" data-build="type" data-label={words.build.title}>{words.talk.title}</span></h2>
          <p className="talk-body">{words.talk.body}</p>
          <div data-build="place" data-label={words.build.key}><Prompt copy={COPY[lang]} lang={lang} /></div>
          <div className="notes" data-part="notes" />
        </section>

        <section className="how" data-part="how">
          <Painted name="bank" className="bank bank-above" />
          <Tree label={words.eggs.tree} />
          <Show words={words} lang={lang} />
          <Painted name="bank" className="bank" />
        </section>

        <section className="get" data-part="focus" aria-labelledby="focus-title">
          <Focus words={words.focus} build={words.build} lang={lang} />
          <div data-build="place" data-label={words.build.button}><Download words={words.download} /></div>
        </section>
      </main>

      <div className="foot" data-part="footer">
        <Foot words={words.foot} lang={lang} route="home" />
      </div>
    </div>
  );
}
