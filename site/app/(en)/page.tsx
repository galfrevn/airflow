import type { Metadata } from "next";
import { Page } from "@/components/Page";
import { alternatesOf } from "@/lib/links";

export const metadata: Metadata = { alternates: alternatesOf("home", "en") };

export default function Home() {
  return <Page lang="en" />;
}
