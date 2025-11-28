import { Button } from './ui/button'

export function Header() {
  return (
    <header className="bg-white border-b border-gray-100 sticky top-0 z-40">
      <div className="container-responsive flex items-center justify-between py-4">
        <div className="flex items-center gap-3">
          <a 
            href="#" 
            target="_blank" 
            rel="noopener noreferrer"
            className="flex items-center gap-3 hover:opacity-80 transition-opacity"
          >
            <img 
              src="./image/logo.png" 
              alt="Мой сайт Демо" 
              className="h-12 w-auto"
            />
          </a>
          <div className="text-sm text-gray-600 font-medium">
            Разработчик ИТ-решений на платформе «1С»
          </div>
        </div>
        <div className="flex items-center gap-4">
          <div className="hidden sm:block text-right">
            <div className="text-sm text-gray-700">Отдел продаж</div>
            <div className="text-sm font-medium text-gray-900">Телефон: ваш телефон</div>
            <div className="text-sm font-medium text-gray-900">E-mail: ваш логин</div>
          </div>
          <div className="flex gap-2">
            <Button 
              variant="secondary" 
              onClick={() => window.open('#', '_blank')}
            >
              Новости
            </Button>
            <Button 
              variant="primary" 
              onClick={() => window.open('mailto:ваш логин?subject=Вопрос по админ-панели 1С', '_blank')}
            >
              Написать нам
            </Button>
          </div>
        </div>
      </div>
    </header>
  )
}


