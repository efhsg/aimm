import type { NextConfig } from "next";

// Het scherm praat via /api met de server.
const nextConfig: NextConfig = {
  env: { NEXT_PUBLIC_AIMM_BUILD: crypto.randomUUID() },
  poweredByHeader: false,
  // Een verversing haalt meerdere volledige jaarverslagen achter elkaar op.
  experimental: { proxyTimeout: 5 * 60_000 },
  rewrites: async () => [{ source: "/api/v1/:path*", destination: "http://api:8000/api/v1/:path*" }],
};

export default nextConfig;
