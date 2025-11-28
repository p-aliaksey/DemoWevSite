import { Button } from './ui/button'

export type SiteItem = {
  name: string
  url: string
  state?: string
}

export function SiteCard({ site, onOpen }: { site: SiteItem; onOpen: (url: string) => void }) {
  return (
    <div className="card p-5 hover:shadow-lg transition-shadow">
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-lg font-semibold text-gray-900">{site.name}</div>
          <div className="text-sm text-gray-600 mt-1 break-all">{site.url}</div>
          {site.state && (
            <div className="mt-2 inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
              {site.state}
            </div>
          )}
        </div>
        <div className="flex-shrink-0">
          <Button onClick={() => onOpen(site.url)}>Открыть</Button>
        </div>
      </div>
    </div>
  )
}


