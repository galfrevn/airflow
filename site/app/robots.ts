import type { MetadataRoute } from "next";
import { DOWNLOAD_PATH, LANGUAGES, pathOf, ROUTES, SITE_URL } from "@/lib/links";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: ROUTES.flatMap((route) => LANGUAGES.map((lang) => pathOf(route, lang))),
      disallow: DOWNLOAD_PATH,
    },
    sitemap: `${SITE_URL}/sitemap.xml`,
  };
}
