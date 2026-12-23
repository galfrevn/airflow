"use client";

import { choose } from "@/lib/appearance";

/** The moon of the dark page. Pressing it brings the day back. */
export function Moon({ label }: { label: string }) {
  return <button type="button" className="moon" aria-label={label} onClick={() => choose("light")} />;
}
