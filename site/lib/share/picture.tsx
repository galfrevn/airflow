import type { Route } from "@/lib/links";
import type { ShareText } from "@/lib/share/text";

export type Art = { tower: string; bank: string };

const CLOUD = "M17 42a13 13 0 0 1-2.2-25.8A18 18 0 0 1 49.5 14 14 14 0 0 1 48 42z";

function Mark({ width }: { width: number }) {
  return (
    <svg width={width} height={Math.round((width * 44) / 64)} viewBox="0 0 64 44">
      <defs>
        <linearGradient id="mark" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffc98f" />
          <stop offset="0.55" stopColor="#ff8a3d" />
          <stop offset="1" stopColor="#f58fb0" />
        </linearGradient>
      </defs>
      <path d={CLOUD} fill="url(#mark)" />
    </svg>
  );
}

/* eslint-disable @next/next/no-img-element -- drawn by ImageResponse, not by the browser */
function Sky({ route, art }: { route: Route; art: Art }) {
  return (
    <div style={{ display: "flex", position: "absolute", left: 0, top: 0, width: "100%", height: "100%" }}>
      {route === "home" && <img src={art.tower} width={440} height={400} alt="" style={{ position: "absolute", left: 850, top: 70 }} />}
      {route === "home" && <div style={{ display: "flex", position: "absolute", left: 800, top: 326 }}><Mark width={250} /></div>}
      <img src={art.bank} width={1800} height={248} alt="" style={{ position: "absolute", left: -300, bottom: route === "home" ? -24 : -120 }} />
    </div>
  );
}

/** The share picture of a page: the sky, the serif and the mark of the site. */
export function Picture({ route, text, art }: { route: Route; text: ShareText; art: Art }) {
  return (
    <div style={{ display: "flex", position: "relative", width: "100%", height: "100%", fontFamily: "EB Garamond", color: "#ffffff", backgroundImage: "linear-gradient(180deg, #1873b3 0%, #2f9bd6 100%)" }}>
      <Sky route={route} art={art} />
      <div style={{ display: "flex", flexDirection: "column", position: "absolute", left: 64, top: 48 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14, fontSize: 40 }}>
          <Mark width={52} />
          Airflow
        </div>
        <div style={{ display: "flex", flexDirection: "column", marginTop: 40, fontSize: 88, lineHeight: 1.04, letterSpacing: -2 }}>
          {text.headline.map((line) => <div key={line}>{line}</div>)}
        </div>
        <div style={{ display: "flex", width: route === "home" ? 620 : 920, marginTop: 24, fontSize: 31, lineHeight: 1.3, opacity: 0.92 }}>{text.summary}</div>
        {text.figures.length > 0 && (
          <div style={{ display: "flex", gap: 48, marginTop: 52 }}>
            {text.figures.map((figure) => (
              <div key={figure.label} style={{ display: "flex", flexDirection: "column", width: 320 }}>
                <div style={{ display: "flex", fontSize: 80, lineHeight: 1 }}>{figure.value}</div>
                <div style={{ display: "flex", marginTop: 6, fontSize: 24, opacity: 0.92 }}>{figure.label}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
