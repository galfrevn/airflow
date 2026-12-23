import type { ShareText } from "@/lib/share/text";

const CLOUD = "M17 42a13 13 0 0 1-2.2-25.8A18 18 0 0 1 49.5 14 14 14 0 0 1 48 42z";
const MARK = ["#ffc98f", "#ff8a3d", "#f58fb0"];
const BAND_TOP = 470;

const TRAIL = [
  { width: 170, left: -24, fill: "#63b4e1" },
  { width: 215, left: 55, fill: "#a9d6f0" },
  { width: 270, left: 150, fill: "#f5faff" },
  { width: 330, left: 265, fill: "#ffc98f" },
  { width: 400, left: 380, fill: "#f58fb0" },
  { width: 480, left: 510, fill: "#f0772a" },
];
const FRONT = { width: 570, left: 615 };

function Cloud({ width, fill }: { width: number; fill?: string }) {
  return (
    <svg width={width} height={Math.round((width * 44) / 64)} viewBox="0 0 64 44">
      <defs>
        <linearGradient id="mark" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor={MARK[0]} />
          <stop offset="0.55" stopColor={MARK[1]} />
          <stop offset="1" stopColor={MARK[2]} />
        </linearGradient>
      </defs>
      <path d={CLOUD} fill={fill ?? "url(#mark)"} />
    </svg>
  );
}

/** Seats a cloud on the edge of the band: its flat base is 2 of 44 units above the box. */
function Seated({ width, left, fill }: { width: number; left: number; fill?: string }) {
  return (
    <div style={{ display: "flex", position: "absolute", left, top: BAND_TOP - Math.round((width * 42) / 64) }}>
      <Cloud width={width} fill={fill} />
    </div>
  );
}

/** The share picture of a page: the clouds of the mark drifting across the sky, over the name. */
export function Picture({ text }: { text: ShareText }) {
  return (
    <div style={{ display: "flex", position: "relative", width: "100%", height: "100%", fontFamily: "EB Garamond", color: "#14283a", backgroundImage: "linear-gradient(180deg, #1873b3 0%, #2f9bd6 100%)" }}>
      {TRAIL.map((cloud) => <Seated key={cloud.left} {...cloud} />)}
      <Seated {...FRONT} />
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", position: "absolute", left: 0, top: BAND_TOP, width: 1200, height: 630 - BAND_TOP, padding: "0 64px", background: "#f5faff" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 24, fontSize: 112, lineHeight: 1, letterSpacing: -2 }}>
          <Cloud width={120} />
          Airflow
        </div>
        {text.section && <div style={{ display: "flex", fontSize: 56, color: "#48606f" }}>{text.section}</div>}
      </div>
    </div>
  );
}
