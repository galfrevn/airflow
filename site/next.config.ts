import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  experimental: { globalNotFound: true },
  reactStrictMode: true,
  trailingSlash: true,
};

export default nextConfig;
