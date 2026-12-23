import type { NextConfig } from "next";

const ONE_YEAR_IN_SECONDS = 31536000;

const REPORT_ONLY_POLICY = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self'",
  "media-src 'self'",
  "font-src 'self'",
  "connect-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join("; ");

const SECURITY_HEADERS = [
  { key: "Content-Security-Policy", value: "frame-ancestors 'none'" },
  { key: "Content-Security-Policy-Report-Only", value: REPORT_ONLY_POLICY },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "microphone=(self), camera=(), geolocation=()" },
];

const KEPT_FOR_A_YEAR = [
  { key: "Cache-Control", value: `public, max-age=${ONE_YEAR_IN_SECONDS}, immutable` },
];

const nextConfig: NextConfig = {
  reactStrictMode: true,
  trailingSlash: true,
  async headers() {
    return [
      { source: "/:path*", headers: SECURITY_HEADERS },
      ...["fonts", "sky", "clips", "logos"].map((folder) => ({ source: `/${folder}/:path*`, headers: KEPT_FOR_A_YEAR })),
    ];
  },
};

export default nextConfig;
