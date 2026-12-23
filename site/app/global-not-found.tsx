import type { Metadata } from "next";
import { headers } from "next/headers";
import { Lost } from "@/components/Lost";
import { SET_APPEARANCE } from "@/lib/appearance";
import type { Lang } from "@/lib/copy";
import { LOST_WORDS } from "@/lib/lostwords";
import { LANG_HEADER } from "@/lib/requestlang";
import "@/components/arc/foundation.css";
import "./sky.css";
import "./app.css";
import "./night.css";

async function readLang(): Promise<Lang> {
  return (await headers()).get(LANG_HEADER) === "es" ? "es" : "en";
}

export async function generateMetadata(): Promise<Metadata> {
  return { title: `Airflow: ${LOST_WORDS[await readLang()].title}`, icons: { icon: "/icon.svg" } };
}

export default async function GlobalNotFound() {
  const lang = await readLang();
  return (
    <html lang={lang} data-accent="neutral" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: SET_APPEARANCE }} />
      </head>
      <body>
        <Lost lang={lang} />
      </body>
    </html>
  );
}
