import type { Lang } from "@/lib/copy";

type LostWords = { title: string; body: string; home: string; benchmarks: string };

export const LOST_WORDS: Record<Lang, LostWords> = {
  en: { title: "This page is not here", body: "That address does not exist. Go back to the start or see the benchmarks.", home: "Back to the start", benchmarks: "See the benchmarks" },
  es: { title: "Esta página no está acá", body: "Esa dirección no existe. Volvé al inicio o mirá los benchmarks.", home: "Volver al inicio", benchmarks: "Ver los benchmarks" },
};
