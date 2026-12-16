import type { NextConfig } from "next";

// Het scherm praat via /api met de server.
const nextConfig: NextConfig = {
  poweredByHeader: false,
  rewrites: async () => [{ source: "/api/:path*", destination: "http://api:8000/api/:path*" }],
};

export default nextConfig;
