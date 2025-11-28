"use client"
import { useEffect, useMemo, useState } from 'react'
import { Header } from '@/components/Header'
import { SiteCard, type SiteItem } from '@/components/SiteCard'
import { Button } from '@/components/ui/button'

const RAW_BACKEND_BASE = process.env.NEXT_PUBLIC_BACKEND_URL

function buildApiUrl(suffix: string) {
  const base = (RAW_BACKEND_BASE && RAW_BACKEND_BASE.trim()) ? RAW_BACKEND_BASE.trim() : 'api'
  const cleanedBase = base.replace(/\/$/, '')
  // Полный URL (http/https)
  if (/^https?:/i.test(cleanedBase)) return `${cleanedBase}${suffix}`
  // Всегда используем ОТНОСИТЕЛЬНЫЙ путь для совместимости с подкаталогом IIS
  const relativeBase = cleanedBase.replace(/^\//, '')
  return `${relativeBase}${suffix}`
}

export default function HomePage() {
  const [sites, setSites] = useState<SiteItem[]>([])
  const [query, setQuery] = useState('')
  const [selectedUrl, setSelectedUrl] = useState<string | null>(null)
  const [selectedSite, setSelectedSite] = useState<SiteItem | null>(null)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const EXCLUDE = useMemo(() => ({
    exact: new Set(['Rpc', 'RpcWithCert', 'test', '1C-ConfigurationDemo']),
    prefixes: ['RDWeb']
  }), [])

  const SITE_OVERRIDES = useMemo(() => ({
    // Переименование и внешний адрес для конкретных баз (пример)
    'Demo_ACC': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_Acc_Lizing': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_CNC': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_CRM_2': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_CRM': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_DO': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_ERP_2_5': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_ERP_Poligrafia': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_ERP_UpsStroy2': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_Inv': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_KA_Be': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_OhrTruda': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_OhrTruda_OT-SOFT': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_PDM': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_PLM': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_RetailBE': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_TLE': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_TOIR': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_TradeBe': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_TradeBe_Lizing': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_UAS': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_WMS': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_TLE_Belarusneft': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_Obshchepit': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_AgroERP': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
    'Demo_LIMS': {
      name: 'Ваша база',
      url: 'Ваша ссылка'
    },
  } as Record<string, { name?: string; url?: string }>), [])

  const EXTERNAL_BASE = 'Ваша ссылка'

  useEffect(() => {
    const fetchSites = async () => {
      try {
        setLoading(true)
        const res = await fetch(buildApiUrl('/sites'))
        const data = await res.json()
        const raw: SiteItem[] = data.sites || []
        const transformed = raw.map(s => {
          const o = SITE_OVERRIDES[s.name as keyof typeof SITE_OVERRIDES]
          const originalUrl = o?.url ?? s.url
          // Заменяем localhost на внешний базовый адрес
          let externalUrl = originalUrl
          try {
            const u = new URL(originalUrl)
            if (u.hostname === 'localhost') {
              const pathWithSlash = u.pathname + (u.search || '') + (u.hash || '')
              externalUrl = EXTERNAL_BASE.replace(/\/$/, '') + pathWithSlash
            }
          } catch (_) {
            // если невалидный URL, оставляем как есть
          }
          return {
            name: o?.name ?? s.name,
            url: externalUrl,
            state: s.state,
          }
        })
        setSites(transformed)
        setError(null) // Сбрасываем ошибку при успешной загрузке
      } catch (e) {
        setError('Не удалось загрузить список сайтов IIS')
      } finally {
        setLoading(false)
      }
    }

    // Загружаем сразу при монтировании
    fetchSites()

    // Настраиваем автоматическое обновление каждые 5 минут
    const interval = setInterval(fetchSites, 5 * 60 * 1000) // 5 минут

    // Очищаем интервал при размонтировании компонента
    return () => clearInterval(interval)
  }, [])

  const filtered = useMemo(() => {
    if (!query) return sites
    const q = query.toLowerCase()
    return sites.filter(s => s.name.toLowerCase().includes(q) || s.url.toLowerCase().includes(q))
  }, [sites, query])

  const visibleSites = useMemo(() => {
    return filtered.filter(s => {
      if (EXCLUDE.exact.has(s.name)) return false
      if (EXCLUDE.prefixes.some(p => s.name.startsWith(p))) return false
      return true
    })
  }, [filtered, EXCLUDE])

  function handleSiteSelect(site: SiteItem) {
    setSelectedUrl(site.url)
    setSelectedSite(site)
  }

  function toggleFullscreen() {
    setIsFullscreen(!isFullscreen)
  }


  return (
    <div className={`min-h-screen flex flex-col ${isFullscreen ? 'fixed inset-0 z-50 bg-white' : ''}`}>
      {!isFullscreen && <Header />}
      <main className={`${isFullscreen ? 'flex-1 flex flex-col' : 'container-responsive py-8 flex-1 w-full'}`}>
        {!isFullscreen && (
          <div className="flex items-center gap-3 mb-6">
            <input id="search"
              value={query}
              onChange={e => setQuery(e.target.value)}
              placeholder="Поиск по названию или ссылке..."
              className="w-full md:w-1/2 border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
            <Button variant="secondary" onClick={() => setQuery('')}>Сброс</Button>
            {selectedUrl && (
              <Button variant="secondary" onClick={toggleFullscreen} className="ml-auto">
                {isFullscreen ? '🪟' : '⛶'} {isFullscreen ? 'Окно' : 'Полный экран'}
              </Button>
            )}
          </div>
        )}

        <div className={`flex gap-6 ${isFullscreen ? 'flex-1' : ''}`}>
          {!isFullscreen && (
            <aside className="w-[400px] hidden lg:block">
              <div className="card p-3 max-h-[78vh] overflow-auto">
                {loading && <div className="text-gray-600">Загрузка сайтов...</div>}
                {error && <div className="text-red-600">{error}</div>}
                {!loading && !error && (
                  <ul className="space-y-0">
                    {visibleSites.map(site => (
                      <li key={site.name + site.url} className="border-b border-brand-200 last:border-b-0">
                        <button
                          onClick={() => handleSiteSelect(site)}
                          className={`w-full text-left px-3 py-3 rounded-none border-0 transition-colors ${selectedUrl===site.url ? 'bg-brand-600 text-white' : 'hover:bg-gray-50'}`}
                          title={site.url}
                        >
                        <div className={`text-sm font-medium leading-tight ${selectedUrl===site.url ? 'text-white' : 'text-gray-900'}`}>{site.name}</div>
                        </button>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </aside>
          )}

          <section className="flex-1 flex flex-col">
            {isFullscreen && selectedUrl && (
              <div className="flex justify-end p-2 bg-gray-50">
                <Button variant="secondary" onClick={toggleFullscreen}>
                  🪟 Окно
                </Button>
              </div>
            )}
            <div className="card overflow-hidden flex-1">
              {selectedUrl ? (
                <iframe 
                  src={selectedUrl} 
                  className={`w-full ${isFullscreen ? 'h-full' : 'h-[75vh]'}`}
                  style={{ height: isFullscreen ? '100%' : undefined }}
                />
              ) : (
                <div className="p-6 text-gray-500 text-xl font-bold text-center">Выберите Вашу базу, чтобы открыть её внутри панели.</div>
              )}
            </div>
          </section>
        </div>
      </main>
      {!isFullscreen && <footer className="text-center text-xs text-gray-500 py-6">© {new Date().getFullYear()} Мой сайт Демо</footer>}
    </div>
  )
}


