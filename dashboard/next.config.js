/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  reactStrictMode: true,
  async rewrites() {
    return [
      {
        source: '/api-proxy/:path*',
        destination: `${process.env.DRIFTGUARD_API_URL || process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/:path*`
      }
    ]
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || process.env.DRIFTGUARD_API_URL || 'http://127.0.0.1:8000'
  }
}
module.exports = nextConfig
