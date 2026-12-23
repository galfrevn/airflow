import { SET_APPEARANCE } from "@/lib/appearance";

const GIVE_UP_MS = 5000;

/** Runs before the first paint: sets the appearance and hides what the pointer is going to build, unless motion is unwelcome or nobody comes to build it. */
export const WAIT_FOR_BUILDER = `${SET_APPEARANCE}(function(){var r=document.documentElement;if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;r.dataset.building=setTimeout(function(){delete r.dataset.building},${GIVE_UP_MS})})()`;
