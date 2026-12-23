import { BENCH_WORDS } from "@/lib/benchwords";
import type { Lang } from "@/lib/copy";
import type { Route } from "@/lib/links";
import { CHOICES, formatCount, type Choice, type ResultRow } from "@/lib/numbers";
import { WORDS } from "@/lib/words";

export type Figure = { value: string; label: string };
export type ShareText = { headline: string[]; summary: string; figures: Figure[] };

const LABELS: Record<Lang, { average: string; best: string; rules: string }> = {
  en: { average: "Live tasks done, on average", best: "Live tasks in the best run", rules: "Commands right with no model" },
  es: { average: "Tareas en vivo, en promedio", best: "Tareas en la mejor corrida", rules: "Órdenes acertadas sin modelo" },
};

const RULES_ROW: Record<Lang, ResultRow["id"]> = { en: "english", es: "spanish" };

function rowsOf(id: Choice["id"]): ResultRow[] {
  const choice = CHOICES.find((candidate) => candidate.id === id);
  if (!choice) throw new Error(`numbers.ts has no choice ${id}`);
  return choice.rows;
}

function figuresOf(lang: Lang): Figure[] {
  const runs = rowsOf("live");
  const rules = rowsOf("rules").find((row) => row.id === RULES_ROW[lang]);
  if (!rules) throw new Error(`numbers.ts has no ${RULES_ROW[lang]} row`);

  const best = runs.reduce((top, run) => (run.passed > top.passed ? run : top));
  const average = Math.round(runs.reduce((sum, run) => sum + run.passed, 0) / runs.length);

  return [
    { value: `${average}/${best.total}`, label: LABELS[lang].average },
    { value: formatCount(best), label: LABELS[lang].best },
    { value: formatCount(rules), label: LABELS[lang].rules },
  ];
}

/** The words and numbers on the share picture of a page. */
export function shareText(route: Route, lang: Lang): ShareText {
  if (route === "home") return { headline: [...WORDS[lang].headline], summary: WORDS[lang].summary, figures: [] };

  return { headline: [BENCH_WORDS[lang].title], summary: BENCH_WORDS[lang].summary, figures: figuresOf(lang) };
}

/** What a person who cannot see the picture would be told: its words and numbers. */
export function shareAlt(route: Route, lang: Lang): string {
  const { headline, summary, figures } = shareText(route, lang);
  const sentences = ["Airflow", ...headline, summary, ...figures.map((figure) => `${figure.label}: ${figure.value}`)];

  return sentences.map((sentence) => (/[.!?]$/.test(sentence) ? sentence : `${sentence}.`)).join(" ");
}
