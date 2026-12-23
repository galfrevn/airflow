import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Airflow",
    short_name: "Airflow",
    start_url: "/",
    display: "standalone",
    background_color: "#1873b3",
    theme_color: "#1873b3",
    icons: [
      { src: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png" },
    ],
  };
}
