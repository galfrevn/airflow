type PaintedName = "tower" | "bank" | "drift-a" | "drift-b" | "drift-c";

const SIZES: Record<PaintedName, { width: number; height: number }> = {
  tower: { width: 1320, height: 1200 },
  bank: { width: 2400, height: 465 },
  "drift-a": { width: 935, height: 385 },
  "drift-b": { width: 935, height: 385 },
  "drift-c": { width: 935, height: 385 },
};

function Piece({ source, className, size }: { source: string; className: string; size: { width: number; height: number } }) {
  // eslint-disable-next-line @next/next/no-img-element -- the static export has no image optimizer
  return <img src={`/sky/${source}.webp`} alt="" width={size.width} height={size.height} className={`painted ${className}`} draggable={false} loading={source.startsWith("night") ? "lazy" : undefined} />;
}

/** One of the painted pieces of the sky, by day and by moonlight. */
export function Painted({ name, className }: { name: PaintedName; className: string }) {
  return (
    <>
      <Piece source={name} className={`${className} by-day`} size={SIZES[name]} />
      <Piece source={`night/${name}`} className={`${className} by-night`} size={SIZES[name]} />
    </>
  );
}
