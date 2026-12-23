import type { Metadata } from "next";
import { Page } from "@/components/Page";
import { alternatesOf } from "@/lib/links";

export const metadata: Metadata = { alternates: alternatesOf("home", "es") };

export default function Inicio() {
  return <Page lang="es" />;
}
