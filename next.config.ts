import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // The partner portal: /p (and any /p/… link) loads a small page that forwards to wherever the portal is running.
  async rewrites() {
    return {
      // The homepage is the "Enter the Vortex" site in public/v (static HTML + three.js).
      beforeFiles: [
        { source: '/', destination: '/v/index.html' },
        // Private pitch pages: /potential/<client> (static HTML in public/potential/<client>/).
        { source: '/potential/:slug', destination: '/potential/:slug/index.html' },
      ],
      afterFiles: [
        { source: '/p', destination: '/p.html' },
        { source: '/p/:path*', destination: '/p.html' },
      ],
      fallback: [],
    };
  },
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'i.ytimg.com',
      },
    ],
  },
};

export default nextConfig;
