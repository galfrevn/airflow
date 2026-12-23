"use client";

import { useState, type CSSProperties } from "react";

const LEAVES = 16;
const COLORS = ["#8fae3a", "#5f8a35", "#d9c936", "#ef7d2b"];

type Leaf = { id: string; style: CSSProperties };

function shake(at: number): Leaf[] {
  return Array.from({ length: LEAVES }, (_, index) => ({
    id: `${at}-${index}`,
    style: {
      left: `${4 + Math.random() * 42}%`, top: `${14 + Math.random() * 40}%`, background: COLORS[index % COLORS.length],
      "--drift": `${-150 + Math.random() * 230}px`, "--spin": `${(Math.random() - 0.3) * 900}deg`, animationDuration: `${1.8 + Math.random() * 1.8}s`, animationDelay: `${Math.random() * 0.35}s`,
    } as CSSProperties,
  }));
}

/** The tree in the wind. Shake it and some leaves come off. */
export function Tree({ label }: { label: string }) {
  const [leaves, setLeaves] = useState<Leaf[]>([]);
  return (
    <button type="button" className="tree" data-part="tree" aria-label={label} onClick={(event) => setLeaves([...leaves.slice(-LEAVES), ...shake(event.timeStamp)])}>
      {/* eslint-disable-next-line @next/next/no-img-element -- the static export has no image optimizer */}
      <img src="/sky/tree.webp" alt="" width={1042} height={724} draggable={false} />
      {leaves.map((leaf) => <i key={leaf.id} className="leaf" style={leaf.style} />)}
    </button>
  );
}
