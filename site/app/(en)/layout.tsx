import type { Metadata } from "next";
import { SITE_URL } from "@/lib/links";
import { WAIT_FOR_BUILDER } from "@/lib/waiting";
import "@/components/arc/foundation.css";
import "../sky.css";
import "../app.css";
import "../screen.css";
import "../bench.css";
import "../night.css";
import "../builder.css";
import "../windows.css";
import "../eggs.css";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: "Airflow: drive your computer by voice",
  icons: { icon: "/icon.svg", apple: "/apple-icon.png" },
  manifest: "/manifest.webmanifest",
  description: "Airflow drives your Mac by voice. It can start acting before you finish the sentence, microphone audio is transcribed on your Mac, and cloud planning is optional.",
  openGraph: {
    url: "./",
    title: "Airflow: drive your computer by voice",
    description: "You speak. Your computer does. An open-source voice agent for the Mac that can start before you finish the sentence.",
    images: [{ url: "/share.png", width: 1200, height: 630, alt: "Airflow. You speak. Your computer does. An orange cloud in a blue sky." }],
    locale: "en_US",
    type: "website",
  },
  twitter: { card: "summary_large_image" },
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" data-accent="neutral" suppressHydrationWarning>
      <head>
        <link rel="preload" href="/fonts/figtree.ttf" as="font" type="font/ttf" crossOrigin="anonymous" />
        <link rel="preload" href="/fonts/eb-garamond.woff2" as="font" type="font/woff2" crossOrigin="anonymous" />
        <script dangerouslySetInnerHTML={{ __html: WAIT_FOR_BUILDER }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
