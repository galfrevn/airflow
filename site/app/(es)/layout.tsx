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
  title: "Airflow: manejá tu computadora con la voz",
  icons: { icon: "/icon.svg" },
  description: "Airflow maneja tu Mac con la voz. Puede actuar antes de que termines la frase, el audio del micrófono se transcribe en tu Mac y el planificador en la nube es opcional.",
  openGraph: {
    url: "./",
    title: "Airflow: manejá tu computadora con la voz",
    description: "Vos hablás. Tu computadora lo hace. Un agente de voz de código abierto para la Mac, que puede empezar antes de que termines la frase.",
    locale: "es_AR",
    type: "website",
  },
  twitter: { card: "summary_large_image" },
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es" data-accent="neutral" suppressHydrationWarning>
      <head>
        <link rel="preload" href="/fonts/figtree.ttf" as="font" type="font/ttf" crossOrigin="anonymous" />
        <link rel="preload" href="/fonts/eb-garamond.woff2" as="font" type="font/woff2" crossOrigin="anonymous" />
        <script dangerouslySetInnerHTML={{ __html: WAIT_FOR_BUILDER }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
