import './globals.css'
import type { ReactNode } from 'react'

export const metadata = {
  title: 'Мой сайт Демо — Админ-панель 1С на IIS',
  description: 'Переключение и просмотр опубликованных баз 1С на IIS',
}

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="ru">
      <body className="min-h-screen antialiased bg-gray-50" suppressHydrationWarning>
        {children}
      </body>
    </html>
  )
}


