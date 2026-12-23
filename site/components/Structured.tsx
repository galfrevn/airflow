/** Structured data for search engines, with `<` escaped so that no text can close the script. */
export function Structured({ data }: { data: object }) {
  return <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(data).replace(/</g, "\\u003c") }} />;
}
