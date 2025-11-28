/** @type {import('next').NextConfig} */
const nextConfig = {
  // Генерируем полностью статический билд (Next 13/14 App Router поддерживает)
  // Результат окажется в папке `out` после `next build`.
  output: 'export',
  // Используем относительные пути к ассетам, чтобы работать из подкаталога IIS
  assetPrefix: './',
  trailingSlash: true,
  images: { unoptimized: true },
  reactStrictMode: true,
  experimental: {
    typedRoutes: true
  }
}

export default nextConfig


