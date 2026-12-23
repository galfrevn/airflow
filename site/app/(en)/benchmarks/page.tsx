import type { Metadata } from "next";
import { Benchmarks } from "@/components/Benchmarks";
import { alternatesOf } from "@/lib/links";

const title = "Airflow benchmarks: measured in the open";
const description = "Every full run of Airflow on 15 live tasks, the good and the bad, with recordings of real runs at real speed.";

export const metadata: Metadata = {
  title,
  description,
  openGraph: { url: "./", title, description, locale: "en_US", type: "website" },
  alternates: alternatesOf("benchmarks", "en"),
};

export default function Page() {
  return <Benchmarks lang="en" />;
}
