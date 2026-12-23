const APPEARANCE_KEY = "airflow-appearance";
const DARK_QUERY = "(prefers-color-scheme: dark)";

export type Choice = "dark" | "light" | null;

/** The saved choice, or null when nothing is saved or the storage refuses. */
export function readChoice(): Choice {
  try {
    const saved = localStorage.getItem(APPEARANCE_KEY);
    return saved === "dark" || saved === "light" ? saved : null;
  } catch {
    return null;
  }
}

/** Saves the choice (null forgets it, so the system decides again) and paints the page with it. */
export function choose(choice: Choice): void {
  try {
    if (choice) localStorage.setItem(APPEARANCE_KEY, choice);
    else localStorage.removeItem(APPEARANCE_KEY);
  } catch {
    // The page still changes for this visit when the storage refuses.
  }
  const dark = choice ? choice === "dark" : matchMedia(DARK_QUERY).matches;
  if (dark) document.documentElement.dataset.theme = "dark";
  else delete document.documentElement.dataset.theme;
}

/** Runs before the first paint: the saved choice, else the system, which is followed live while nothing is saved. */
export const SET_APPEARANCE = `(function(){var r=document.documentElement,q=matchMedia("${DARK_QUERY}");function s(){try{var v=localStorage.getItem("${APPEARANCE_KEY}");return v==="dark"||v==="light"?v:null}catch(e){return null}}function p(){var c=s(),d=c?c==="dark":q.matches;if(d)r.dataset.theme="dark";else delete r.dataset.theme}p();q.addEventListener("change",function(){if(!s())p()})})();`;
