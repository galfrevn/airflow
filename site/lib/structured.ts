import type { Lang } from "@/lib/copy";
import { addressOf, DOWNLOAD_PATH, LICENSE_URL, SITE_URL } from "@/lib/links";
import { WORDS } from "@/lib/words";

export type SoftwareApplication = {
  "@context": "https://schema.org";
  "@type": "SoftwareApplication";
  name: string;
  description: string;
  url: string;
  inLanguage: Lang;
  operatingSystem: string;
  applicationCategory: string;
  softwareVersion?: string;
  offers: { "@type": "Offer"; price: string; priceCurrency: string };
  license: string;
  downloadUrl: string;
};

/** What the home page is, for search engines: a free, open source voice agent for the Mac. */
export function describeApplication(lang: Lang, version: string | null): SoftwareApplication {
  return {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    name: "Airflow",
    description: WORDS[lang].summary,
    url: addressOf("home", lang),
    inLanguage: lang,
    operatingSystem: "macOS 14 or later",
    applicationCategory: "UtilitiesApplication",
    ...(version && { softwareVersion: version }),
    offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
    license: LICENSE_URL,
    downloadUrl: `${SITE_URL}${DOWNLOAD_PATH}`,
  };
}
