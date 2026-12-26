import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // The partner portal: /p (and any /p/… link) loads a small page that forwards to wherever the portal is running.
  // Easy-to-mistype pitch links land on the right page.
  async redirects() {
    return ['zachgordon', 'zach', 'zach_gordon', 'zach-gordon.', 'zach-gordon,'].map((v) => ({
      source: `/potential/${v}`, destination: '/potential/zach-gordon', permanent: false,
    }));
  },
  async rewrites() {
    return {
      // The homepage is the "Enter the Vortex" site in public/v (static HTML + three.js).
      beforeFiles: [
        { source: '/', destination: '/v/index.html' },
        // Private pitch pages: /potential/<client> (static HTML in public/potential/<client>/).
        { source: '/potential/:slug', destination: '/potential/:slug/index.html' },
        // Sub-pages: /potential/<client>/<page> (no dot, so files like actors.json still load).
        { source: '/potential/:slug/:page([a-z0-9-]+)', destination: '/potential/:slug/:page/index.html' },
        // Partner pages: /partner/<client>/<page> (static HTML in public/partner/<client>/).
        { source: '/partner/:slug/:page([a-z0-9-]+)', destination: '/partner/:slug/:page/index.html' },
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
