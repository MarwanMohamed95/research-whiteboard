import type { NextConfig } from "next";

// Static export served by the backend on 127.0.0.1 (research R13): no Node server at run time,
// no image optimization service and no remote images.
const nextConfig: NextConfig = {
  output: "export",
  images: {
    unoptimized: true,
    remotePatterns: [],
  },
};

export default nextConfig;
