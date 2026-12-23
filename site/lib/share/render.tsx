import { ImageResponse } from "next/og";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { Route } from "@/lib/links";
import { Picture } from "@/lib/share/picture";
import { shareText } from "@/lib/share/text";

export const SHARE_SIZE = { width: 1200, height: 630 };
export const SHARE_TYPE = "image/png";

const SERIF = join(process.cwd(), "lib", "share", "eb-garamond.ttf");

/** Draws the share picture of a page, at build time. */
export async function renderShare(route: Route): Promise<ImageResponse> {
  return new ImageResponse(<Picture text={shareText(route)} />, {
    ...SHARE_SIZE,
    fonts: [{ name: "EB Garamond", data: await readFile(SERIF), weight: 400, style: "normal" }],
  });
}
