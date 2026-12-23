import { ImageResponse } from "next/og";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { Lang } from "@/lib/copy";
import type { Route } from "@/lib/links";
import { Picture } from "@/lib/share/picture";
import { shareText } from "@/lib/share/text";

export const SHARE_SIZE = { width: 1200, height: 630 };
export const SHARE_TYPE = "image/png";

const FOLDER = join(process.cwd(), "lib", "share");

async function readPng(name: string): Promise<string> {
  return `data:image/png;base64,${(await readFile(join(FOLDER, `${name}.png`))).toString("base64")}`;
}

/** Draws the share picture of a page in one language, at build time. */
export async function renderShare(route: Route, lang: Lang): Promise<ImageResponse> {
  const [serif, tower, bank] = await Promise.all([readFile(join(FOLDER, "eb-garamond.ttf")), readPng("tower"), readPng("bank")]);

  return new ImageResponse(<Picture route={route} text={shareText(route, lang)} art={{ tower, bank }} />, {
    ...SHARE_SIZE,
    fonts: [{ name: "EB Garamond", data: serif, weight: 400, style: "normal" }],
  });
}
