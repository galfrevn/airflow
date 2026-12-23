"use client";

import { useSyncExternalStore } from "react";
import { choose } from "@/lib/appearance";

function subscribe(notify: () => void): () => void {
  const watcher = new MutationObserver(notify);
  watcher.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  return () => watcher.disconnect();
}

const isDark = (): boolean => document.documentElement.dataset.theme === "dark";

/** The button of the nav that switches between the day and the night. */
export function Appearance({ label }: { label: string }) {
  const dark = useSyncExternalStore(subscribe, isDark, () => false);

  return (
    <button type="button" className="appearance" aria-label={label} aria-pressed={dark} onClick={() => choose(dark ? "light" : "dark")}>
      <svg className="appearance-sun" viewBox="0 0 16 16" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" aria-hidden="true">
        <circle cx="8" cy="8" r="3" />
        <path d="M8 1.5v1.5M8 13v1.5M1.5 8H3M13 8h1.5M3.4 3.4l1 1M11.6 11.6l1 1M3.4 12.6l1-1M11.6 4.4l1-1" />
      </svg>
      <svg className="appearance-moon" viewBox="0 0 16 16" width="17" height="17" fill="currentColor" aria-hidden="true">
        <path d="M13.5 9.6A5.800 5.800 0 0 1 6.400 2.500a5.800 5.800 0 1 0 7.100 7.100z" />
      </svg>
    </button>
  );
}
