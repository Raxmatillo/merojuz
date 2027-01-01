/** @type {import('next').NextConfig} */
const nextConfig = {
  poweredByHeader: false,
  reactStrictMode: true,
  async redirects() {
    return [{ source: "/blog", destination: "/blog/", permanent: true }];
  }
};

export default nextConfig;
