import type { Metadata } from "next";
import { Benchmarks } from "@/components/Benchmarks";

const title = "Benchmarks de Airflow: medidos a la vista";
const description = "Todas las corridas completas de Airflow en 15 tareas en vivo, las buenas y las malas, con grabaciones reales a velocidad real.";

export const metadata: Metadata = {
  title,
  description,
  openGraph: { url: "./", title, description, locale: "es_AR", type: "website" },
};

export default function Pagina() {
  return <Benchmarks lang="es" />;
}
