import type { MetadataRoute } from "next";
import { addressOf, LANGUAGES, languagesOf, ROUTES } from "@/lib/links";

export default function sitemap(): MetadataRoute.Sitemap {
  return ROUTES.flatMap((route) =>
    LANGUAGES.map((lang) => ({ url: addressOf(route, lang), alternates: { languages: languagesOf(route) } })),
  );
}
