from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse
from typing import Dict, List, Any

app = FastAPI(title="1C Hardware Recommender")

# Эталонные рекомендации
recommendations: Dict[str, List[Dict[str, Any]]] = {
    "ERP": [
        {"users": 20, "cpu": 4, "ram": 32, "iops": 1500,
         "server": "HPE DL380 Gen10 (Xeon Silver)",
         "disks": "RAID1 SSD Intel D3-S4610 120+200 ГБ",
         "infra": "Сервер приложений + SQL в одном узле"},
        {"users": 100, "cpu": 16, "ram": 192, "iops": 6000,
         "server": "Lenovo ThinkSystem SR650 (Xeon Gold 6138)",
         "disks": "RAID1 SSD 480 ГБ + RAID1 HDD 1 ТБ",
         "infra": "Сервер приложений + SQL, выделенный RAID для TempDB"},
        {"users": 300, "cpu": 48, "ram": 580, "iops": 30000,
         "server": "Dell PowerEdge R740 (2×Xeon Gold)",
         "disks": "СХД HPE MSA 1050, SSD + HDD",
         "infra": "Рекомендуется разносить сервер приложений и SQL"},
        {"users": 800, "cpu": 128, "ram": 1536, "iops": 48000,
         "server": "2× HPE DL380 Gen10 (кластер)",
         "disks": "RAID10 NVMe ≥2 ТБ + HDD ≥4 ТБ",
         "infra": "Обязателен кластер: отдельный SQL + отдельные серверы приложений"},
    ],
    "Бухгалтерия": [
        {"users": 50, "cpu": 4, "ram": 24, "iops": 3000,
         "server": "HPE DL360 Gen10 (Xeon Silver 4112)",
         "disks": "RAID1 SSD 200 ГБ + HDD 500 ГБ",
         "infra": "Один сервер (приложения + SQL)"},
        {"users": 150, "cpu": 12, "ram": 64, "iops": 9000,
         "server": "Dell PowerEdge R740",
         "disks": "RAID10 SSD 400 ГБ + HDD 1 ТБ",
         "infra": "Разумно выделить SQL-сервер"},
        {"users": 500, "cpu": 20, "ram": 204, "iops": 30000,
         "server": "Lenovo SR650 (Xeon Gold)",
         "disks": "RAID10 SSD ≥1 ТБ + HDD ≥2 ТБ",
         "infra": "Лучше использовать 2 сервера: SQL отдельно"},
    ],
    "Документооборот": [
        {"users": 30, "cpu": 2, "ram": 16, "iops": 2500,
         "server": "HPE DL360 Gen10 (Xeon Silver 4112)",
         "disks": "RAID1 SSD 120+200 ГБ",
         "infra": "Один сервер"},
        {"users": 2000, "cpu": 80, "ram": 804, "iops": 80000,
         "server": "Кластер Dell PowerEdge R740",
         "disks": "RAID10 NVMe ≥3 ТБ + HDD ≥4 ТБ",
         "infra": "Обязательно кластер, SQL и 1С разнесены"},
    ],
    "RDP": [
        {"users": 50, "cpu": 4, "ram": 18, "iops": 200,
         "server": "HPE DL360 Gen10",
         "disks": "RAID1 SSD 120 ГБ",
         "infra": "Сервер терминалов для 1С"},
        {"users": 200, "cpu": 16, "ram": 64, "iops": 2000,
         "server": "Lenovo SR650",
         "disks": "SSD 500 ГБ",
         "infra": "Кластер терминальных серверов (2 узла)"},
    ]
}

CPU_FREQ = "≥3.2 ГГц"


def interpolate(val1: Dict[str, Any], val2: Dict[str, Any], users: int) -> Dict[str, Any]:
    u1, u2 = val1["users"], val2["users"]
    ratio = (users - u1) / (u2 - u1)

    cpu = round(val1["cpu"] + (val2["cpu"] - val1["cpu"]) * ratio)
    ram = round(val1["ram"] + (val2["ram"] - val1["ram"]) * ratio)
    iops = round(val1["iops"] + (val2["iops"] - val1["iops"]) * ratio)

    return {
        "users": users, "cpu": cpu, "ram": ram, "iops": iops,
        "server": val2.get("server", ""), "disks": val2.get("disks", ""),
        "infra": val2.get("infra", "")
    }


def scale_up(last: Dict[str, Any], users: int) -> Dict[str, Any]:
    factor = users / last["users"]

    cpu = round(last["cpu"] * factor)
    ram = round(last["ram"] * factor)
    iops = round(last["iops"] * (factor ** 1.1))

    return {
        "users": users, "cpu": cpu, "ram": ram, "iops": iops,
        "server": "Кластер из нескольких серверов (HPE/Dell/Lenovo)",
        "disks": "СХД RAID10 NVMe + HDD backup",
        "infra": "Масштабируемая инфраструктура с балансировкой нагрузки"
    }


def get_recommendation(config: str, users: int) -> Dict[str, Any]:
    if config not in recommendations:
        raise ValueError(f"Конфигурация '{config}' пока не поддерживается")

    recs = sorted(recommendations[config], key=lambda x: x["users"])

    for rec in recs:
        if users == rec["users"]:
            return rec

    for i in range(len(recs) - 1):
        if recs[i]["users"] < users < recs[i + 1]["users"]:
            return interpolate(recs[i], recs[i + 1], users)

    if users > recs[-1]["users"]:
        return scale_up(recs[-1], users)

    return recs[0]


def format_spec(config: str, users: int) -> Dict[str, Any]:
    rec = get_recommendation(config, users)

    return {
        "Конфигурация": config,
        "Пользователи": users,
        "CPU": f"от {rec['cpu']} ядер {CPU_FREQ}",
        "RAM": f"от {rec['ram']} ГБ",
        "Диски": f"{rec['disks']} (≈ {rec['iops']} IOPS)",
        "Рекомендуемый сервер": rec['server'],
        "Описание инфраструктуры": rec['infra'] or "Стандартный сервер",
    }


@app.get("/recommend")
def recommend(config: str = Query(...), users: int = Query(...)):
    return format_spec(config, users)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return """
    <!DOCTYPE html>
    <html lang="ru">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Калькулятор оборудования для 1С</title>
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
          * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
          }
          
          body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
          }
          
          .container {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 40px;
            border-radius: 20px;
            max-width: 1200px;
            margin: 0 auto;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
          }
          
          .header {
            text-align: center;
            margin-bottom: 40px;
          }
          
          .header h1 {
            color: #2c3e50;
            font-size: 2.5rem;
            margin-bottom: 10px;
            font-weight: 700;
          }
          
          .header p {
            color: #7f8c8d;
            font-size: 1.1rem;
          }
          
          .form-section {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.05);
          }
          
          .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
          }
          
          .form-group {
            display: flex;
            flex-direction: column;
          }
          
          .form-group label {
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 8px;
            font-size: 1rem;
          }
          
          .form-group input, .form-group select {
            padding: 12px 16px;
            border: 2px solid #e9ecef;
            border-radius: 10px;
            font-size: 1rem;
            transition: all 0.3s ease;
            background: white;
          }
          
          .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
          }
          
          .calculate-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 10px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            width: 100%;
            margin-top: 20px;
            position: relative;
            overflow: hidden;
          }
          
          .calculate-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
          }
          
          .calculate-btn:active {
            transform: translateY(0);
          }
          
          .calculate-btn i {
            margin-right: 8px;
          }
          
          .result {
            margin-top: 30px;
            padding: 25px;
            background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
            border-radius: 15px;
            border-left: 5px solid #667eea;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            display: none;
          }
          
          .result h3 {
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.5rem;
            display: flex;
            align-items: center;
          }
          
          .result h3 i {
            margin-right: 10px;
            color: #667eea;
          }
          
          .result-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 0;
            border-bottom: 1px solid rgba(102, 126, 234, 0.1);
          }
          
          .result-item:last-child {
            border-bottom: none;
          }
          
          .result-label {
            font-weight: 600;
            color: #2c3e50;
            flex: 1;
          }
          
          .result-value {
            color: #667eea;
            font-weight: 500;
            text-align: right;
            flex: 2;
          }
          
          .diagram-section {
            margin-top: 30px;
            background: #f8f9fa;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.05);
          }
          
          .diagram-title {
            text-align: center;
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.3rem;
            font-weight: 600;
          }
          
          #diagram {
            width: 100%;
            height: 400px;
            background: white;
            border-radius: 10px;
            border: 2px solid #e9ecef;
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.05);
          }
          
          .loading {
            display: none;
            text-align: center;
            padding: 20px;
            color: #667eea;
          }
          
          .loading i {
            animation: spin 1s linear infinite;
            font-size: 2rem;
            margin-bottom: 10px;
          }
          
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
          
          .fade-in {
            animation: fadeIn 0.5s ease-in;
          }
          
          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
          }
          
          @media (max-width: 768px) {
            .container {
              padding: 20px;
              margin: 10px;
            }
            
            .header h1 {
              font-size: 2rem;
            }
            
            .form-row {
              grid-template-columns: 1fr;
            }
            
            .result-item {
              flex-direction: column;
              align-items: flex-start;
            }
            
            .result-value {
              text-align: left;
              margin-top: 5px;
            }
          }
          
          .server-box {
            fill: #e3f2fd;
            stroke: #667eea;
            stroke-width: 2;
            rx: 8;
            ry: 8;
          }
          
          .server-text {
            font-family: 'Segoe UI', sans-serif;
            font-size: 12px;
            fill: #2c3e50;
            text-anchor: middle;
            dominant-baseline: middle;
          }
          
          .connection-line {
            stroke: #667eea;
            stroke-width: 2;
            fill: none;
            marker-end: url(#arrowhead);
          }
          
          .connection-label {
            font-family: 'Segoe UI', sans-serif;
            font-size: 10px;
            fill: #667eea;
            text-anchor: middle;
            dominant-baseline: middle;
          }
          
          .actions-section {
            margin-top: 30px;
            background: #f8f9fa;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.05);
          }
          
          .actions-title {
            text-align: center;
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.3rem;
            font-weight: 600;
          }
          
          .action-buttons {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
          }
          
          .action-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 10px;
            font-size: 0.9rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
          }
          
          .action-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
          }
          
          .action-btn:active {
            transform: translateY(0);
          }
          
          .action-btn i {
            font-size: 1rem;
          }
          
          .toast {
            position: fixed;
            top: 20px;
            right: 20px;
            background: #27ae60;
            color: white;
            padding: 15px 20px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            z-index: 1000;
            transform: translateX(400px);
            transition: transform 0.3s ease;
          }
          
          .toast.show {
            transform: translateX(0);
          }
          
          .toast.error {
            background: #e74c3c;
          }
          
          .toast.warning {
            background: #f39c12;
          }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="header">
            <h1><i class="fas fa-calculator"></i> Калькулятор оборудования для 1С</h1>
            <p>Рассчитайте оптимальную конфигурацию серверов для вашей системы 1С</p>
          </div>
          
          <div class="form-section">
          <form onsubmit="getRecommendation(); return false;">
              <div class="form-row">
                <div class="form-group">
                  <label for="config"><i class="fas fa-cogs"></i> Тип конфигурации:</label>
            <select id="config">
                    <option value="ERP">🏢 ERP (Управление предприятием)</option>
                    <option value="Бухгалтерия">📊 Бухгалтерия</option>
                    <option value="Документооборот">📄 Документооборот</option>
                    <option value="RDP">🖥️ RDP (Терминальный сервер)</option>
            </select>
                </div>
                
                <div class="form-group">
                  <label for="users"><i class="fas fa-users"></i> Количество пользователей:</label>
                  <input type="number" id="users" value="100" min="1" max="10000" placeholder="Введите количество пользователей">
                </div>
              </div>
              
              <button type="submit" class="calculate-btn">
                <i class="fas fa-calculator"></i> Рассчитать конфигурацию
              </button>
          </form>
          </div>
          
          <div class="loading" id="loading">
            <i class="fas fa-spinner"></i>
            <p>Рассчитываем оптимальную конфигурацию...</p>
          </div>
          
          <div id="output" class="result"></div>
          
          <div class="actions-section" id="actions" style="display: none;">
            <div class="actions-title">
              <i class="fas fa-tools"></i> Дополнительные действия
            </div>
            <div class="action-buttons">
              <button class="action-btn" onclick="exportToPDF()">
                <i class="fas fa-file-pdf"></i> Экспорт в PDF
              </button>
              <button class="action-btn" onclick="saveConfiguration()">
                <i class="fas fa-save"></i> Сохранить конфигурацию
              </button>
              <button class="action-btn" onclick="shareConfiguration()">
                <i class="fas fa-share"></i> Поделиться
              </button>
              <button class="action-btn" onclick="printConfiguration()">
                <i class="fas fa-print"></i> Печать
              </button>
            </div>
          </div>
          
          <div class="diagram-section">
            <div class="diagram-title">
              <i class="fas fa-sitemap"></i> Архитектура системы
            </div>
            <svg id="diagram" viewBox="0 0 800 400"></svg>
          </div>
        </div>

        <script>
          async function getRecommendation() {
            const config = document.getElementById("config").value;
            const users = document.getElementById("users").value;

            if (!users || users < 1) {
              alert('Пожалуйста, введите корректное количество пользователей');
              return;
            }

            // Показать индикатор загрузки
            document.getElementById("loading").style.display = "block";
            document.getElementById("output").style.display = "none";

            try {
            const resp = await fetch(`/recommend?config=${config}&users=${users}`);
            const data = await resp.json();

              // Скрыть загрузку
              document.getElementById("loading").style.display = "none";

              // Форматированный вывод результатов
              let html = `
                <h3><i class="fas fa-check-circle"></i> Рекомендуемая конфигурация</h3>
                <div class="result-item">
                  <span class="result-label"><i class="fas fa-cogs"></i> Конфигурация:</span>
                  <span class="result-value">${data['Конфигурация']}</span>
                </div>
                <div class="result-item">
                  <span class="result-label"><i class="fas fa-users"></i> Пользователи:</span>
                  <span class="result-value">${data['Пользователи']}</span>
                </div>
                <div class="result-item">
                  <span class="result-label"><i class="fas fa-microchip"></i> Процессор:</span>
                  <span class="result-value">${data['CPU']}</span>
                </div>
                <div class="result-item">
                  <span class="result-label"><i class="fas fa-memory"></i> Память:</span>
                  <span class="result-value">${data['RAM']}</span>
                </div>
                <div class="result-item">
                  <span class="result-label"><i class="fas fa-hdd"></i> Диски:</span>
                  <span class="result-value">${data['Диски']}</span>
                </div>
                <div class="result-item">
                  <span class="result-label"><i class="fas fa-server"></i> Рекомендуемый сервер:</span>
                  <span class="result-value">${data['Рекомендуемый сервер']}</span>
                </div>
                <div class="result-item">
                  <span class="result-label"><i class="fas fa-network-wired"></i> Инфраструктура:</span>
                  <span class="result-value">${data['Описание инфраструктуры']}</span>
                </div>
              `;
              
            document.getElementById("output").innerHTML = html;
            document.getElementById("output").style.display = "block";
              document.getElementById("output").classList.add("fade-in");
              
              // Показать секцию действий
              document.getElementById("actions").style.display = "block";

              // Построение улучшенной схемы
              drawAdvancedDiagram(users, config);
              
              // Сохранить данные для экспорта
              window.currentConfig = data;
              
            } catch (error) {
              document.getElementById("loading").style.display = "none";
              alert('Ошибка при получении рекомендаций. Попробуйте еще раз.');
              console.error('Error:', error);
            }
          }

          function drawAdvancedDiagram(users, config) {
            const svg = document.getElementById("diagram");
            svg.innerHTML = ""; // очистка

            // Добавляем определения для стрелок
            const defs = document.createElementNS("http://www.w3.org/2000/svg", "defs");
            const marker = document.createElementNS("http://www.w3.org/2000/svg", "marker");
            marker.setAttribute("id", "arrowhead");
            marker.setAttribute("markerWidth", "10");
            marker.setAttribute("markerHeight", "7");
            marker.setAttribute("refX", "9");
            marker.setAttribute("refY", "3.5");
            marker.setAttribute("orient", "auto");
            
            const polygon = document.createElementNS("http://www.w3.org/2000/svg", "polygon");
            polygon.setAttribute("points", "0 0, 10 3.5, 0 7");
            polygon.setAttribute("fill", "#667eea");
            marker.appendChild(polygon);
            defs.appendChild(marker);
            svg.appendChild(defs);

            const u = parseInt(users);
            const colors = {
              primary: '#667eea',
              secondary: '#764ba2',
              accent: '#f39c12',
              success: '#27ae60',
              warning: '#e74c3c'
            };

            if (u <= 50) {
              // Минимальная схема - один сервер
              drawServerBox(svg, 320, 160, "Сервер 1С", "1С + SQL + IIS", colors.primary, 140, 60);
              drawConnection(svg, 50, 190, 320, 190, "Пользователи", colors.success);
              drawUserIcon(svg, 50, 190, colors.success);
            } else if (u <= 300) {
              // Средняя схема - разделение серверов
              drawServerBox(svg, 100, 100, "Сервер приложений", "1С + IIS", colors.primary, 140, 60);
              drawServerBox(svg, 300, 50, "Сервер SQL", "SQL Server", colors.secondary, 140, 60);
              drawServerBox(svg, 300, 200, "Сервер лицензий", "1С:Лицензионный сервер", colors.accent, 140, 60);
              drawServerBox(svg, 500, 100, "Сервер разработки", "1С:Разработка", colors.warning, 140, 60);
              
              drawConnection(svg, 50, 130, 100, 130, "Пользователи", colors.success);
              drawConnection(svg, 240, 130, 300, 80, "SQL", colors.secondary);
              drawConnection(svg, 240, 130, 300, 230, "Лицензии", colors.accent);
              drawConnection(svg, 240, 130, 500, 130, "Разработка", colors.warning);
              
              drawUserIcon(svg, 50, 130, colors.success);
            } else {
              // Крупная схема - кластер
              drawServerBox(svg, 50, 100, "Кластер приложений", "1С (несколько узлов)", colors.primary, 140, 60);
              drawServerBox(svg, 250, 50, "SQL Кластер", "SQL Server AlwaysOn", colors.secondary, 140, 60);
              drawServerBox(svg, 250, 200, "Сервер лицензий", "1С:Лицензионный сервер", colors.accent, 140, 60);
              drawServerBox(svg, 450, 100, "Сервер разработки", "1С:Разработка", colors.warning, 140, 60);
              drawServerBox(svg, 450, 250, "Резервный кластер", "1С:Резерв", colors.success, 140, 60);
              
              drawConnection(svg, 20, 130, 50, 130, "Пользователи", colors.success);
              drawConnection(svg, 190, 130, 250, 80, "SQL", colors.secondary);
              drawConnection(svg, 190, 130, 250, 230, "Лицензии", colors.accent);
              drawConnection(svg, 190, 130, 450, 130, "Разработка", colors.warning);
              drawConnection(svg, 190, 130, 450, 280, "Резерв", colors.success);
              
              drawUserIcon(svg, 20, 130, colors.success);
            }

            // Добавляем заголовок схемы
            const title = document.createElementNS("http://www.w3.org/2000/svg", "text");
            title.setAttribute("x", 400);
            title.setAttribute("y", 30);
            title.setAttribute("text-anchor", "middle");
            title.setAttribute("font-size", "16");
            title.setAttribute("font-weight", "bold");
            title.setAttribute("fill", "#2c3e50");
            title.textContent = `Архитектура для ${config} (${users} пользователей)`;
            svg.appendChild(title);
          }

          function drawServerBox(svg, x, y, title, subtitle, color, width = 140, height = 60) {
            // Основной прямоугольник
            const rect = document.createElementNS("http://www.w3.org/2000/svg", "rect");
            rect.setAttribute("x", x);
            rect.setAttribute("y", y);
            rect.setAttribute("width", width);
            rect.setAttribute("height", height);
            rect.setAttribute("fill", color);
            rect.setAttribute("stroke", "#2c3e50");
            rect.setAttribute("stroke-width", "2");
            rect.setAttribute("rx", "8");
            rect.setAttribute("ry", "8");
            rect.setAttribute("opacity", "0.9");
            svg.appendChild(rect);

            // Заголовок
            const titleText = document.createElementNS("http://www.w3.org/2000/svg", "text");
            titleText.setAttribute("x", x + width/2);
            titleText.setAttribute("y", y + 20);
            titleText.setAttribute("text-anchor", "middle");
            titleText.setAttribute("font-size", "12");
            titleText.setAttribute("font-weight", "bold");
            titleText.setAttribute("fill", "white");
            titleText.textContent = title;
            svg.appendChild(titleText);

            // Подзаголовок
            const subtitleText = document.createElementNS("http://www.w3.org/2000/svg", "text");
            subtitleText.setAttribute("x", x + width/2);
            subtitleText.setAttribute("y", y + 35);
            subtitleText.setAttribute("text-anchor", "middle");
            subtitleText.setAttribute("font-size", "10");
            subtitleText.setAttribute("fill", "white");
            subtitleText.textContent = subtitle;
            svg.appendChild(subtitleText);
          }

          function drawConnection(svg, x1, y1, x2, y2, label, color) {
            // Линия соединения
            const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
            line.setAttribute("x1", x1);
            line.setAttribute("y1", y1);
            line.setAttribute("x2", x2);
            line.setAttribute("y2", y2);
            line.setAttribute("stroke", color);
            line.setAttribute("stroke-width", "3");
            line.setAttribute("marker-end", "url(#arrowhead)");
            svg.appendChild(line);

            // Подпись соединения
            if (label) {
              const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
              text.setAttribute("x", (x1 + x2) / 2);
              text.setAttribute("y", (y1 + y2) / 2 - 5);
              text.setAttribute("text-anchor", "middle");
              text.setAttribute("font-size", "10");
              text.setAttribute("font-weight", "bold");
              text.setAttribute("fill", color);
              text.textContent = label;
              svg.appendChild(text);
            }
          }

          function drawUserIcon(svg, x, y, color) {
            // Иконка пользователей
            const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
            circle.setAttribute("cx", x);
            circle.setAttribute("cy", y);
            circle.setAttribute("r", "15");
            circle.setAttribute("fill", color);
            circle.setAttribute("stroke", "#2c3e50");
            circle.setAttribute("stroke-width", "2");
            svg.appendChild(circle);

            const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
            text.setAttribute("x", x);
            text.setAttribute("y", y + 5);
            text.setAttribute("text-anchor", "middle");
            text.setAttribute("font-size", "12");
            text.setAttribute("font-weight", "bold");
            text.setAttribute("fill", "white");
            text.textContent = "👥";
            svg.appendChild(text);
          }

          // Автоматический расчет при изменении значений
          document.getElementById("users").addEventListener("input", function() {
            if (this.value > 0) {
              getRecommendation();
            }
          });

          document.getElementById("config").addEventListener("change", function() {
            getRecommendation();
          });

          // Инициализация при загрузке страницы
          document.addEventListener("DOMContentLoaded", function() {
            getRecommendation();
          });

          // Дополнительные функции
          function showToast(message, type = 'success') {
            const toast = document.createElement('div');
            toast.className = `toast ${type}`;
            toast.textContent = message;
            document.body.appendChild(toast);
            
            setTimeout(() => toast.classList.add('show'), 100);
            setTimeout(() => {
              toast.classList.remove('show');
              setTimeout(() => document.body.removeChild(toast), 300);
            }, 3000);
          }

          function exportToPDF() {
            showToast('Функция экспорта в PDF будет добавлена в следующей версии', 'warning');
          }

          function saveConfiguration() {
            if (!window.currentConfig) {
              showToast('Нет данных для сохранения', 'error');
              return;
            }
            
            const configData = {
              ...window.currentConfig,
              timestamp: new Date().toISOString(),
              url: window.location.href
            };
            
            const dataStr = JSON.stringify(configData, null, 2);
            const dataBlob = new Blob([dataStr], {type: 'application/json'});
            
            const link = document.createElement('a');
            link.href = URL.createObjectURL(dataBlob);
            link.download = `1c-config-${window.currentConfig['Конфигурация']}-${window.currentConfig['Пользователи']}users.json`;
            link.click();
            
            showToast('Конфигурация сохранена!', 'success');
          }

          function shareConfiguration() {
            if (!window.currentConfig) {
              showToast('Нет данных для отправки', 'error');
              return;
            }
            
            const shareText = `Рекомендации по конфигурации 1С:
Конфигурация: ${window.currentConfig['Конфигурация']}
Пользователи: ${window.currentConfig['Пользователи']}
Процессор: ${window.currentConfig['CPU']}
Память: ${window.currentConfig['RAM']}
Диски: ${window.currentConfig['Диски']}
Сервер: ${window.currentConfig['Рекомендуемый сервер']}`;
            
            if (navigator.share) {
              navigator.share({
                title: 'Конфигурация 1С',
                text: shareText,
                url: window.location.href
              });
            } else {
              navigator.clipboard.writeText(shareText).then(() => {
                showToast('Текст скопирован в буфер обмена!', 'success');
              });
            }
          }

          function printConfiguration() {
            const printWindow = window.open('', '_blank');
            const config = window.currentConfig;
            
            printWindow.document.write(`
              <!DOCTYPE html>
              <html>
                <head>
                  <title>Конфигурация 1С - ${config['Конфигурация']}</title>
                  <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    h1 { color: #2c3e50; }
                    .config-item { margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 5px; }
                    .label { font-weight: bold; color: #667eea; }
                    .value { margin-left: 10px; }
                    @media print { body { margin: 0; } }
                  </style>
                </head>
                <body>
                  <h1>Рекомендации по конфигурации 1С</h1>
                  <div class="config-item">
                    <span class="label">Конфигурация:</span>
                    <span class="value">${config['Конфигурация']}</span>
                  </div>
                  <div class="config-item">
                    <span class="label">Пользователи:</span>
                    <span class="value">${config['Пользователи']}</span>
                  </div>
                  <div class="config-item">
                    <span class="label">Процессор:</span>
                    <span class="value">${config['CPU']}</span>
                  </div>
                  <div class="config-item">
                    <span class="label">Память:</span>
                    <span class="value">${config['RAM']}</span>
                  </div>
                  <div class="config-item">
                    <span class="label">Диски:</span>
                    <span class="value">${config['Диски']}</span>
                  </div>
                  <div class="config-item">
                    <span class="label">Рекомендуемый сервер:</span>
                    <span class="value">${config['Рекомендуемый сервер']}</span>
                  </div>
                  <div class="config-item">
                    <span class="label">Инфраструктура:</span>
                    <span class="value">${config['Описание инфраструктуры']}</span>
                  </div>
                  <p><small>Сгенерировано: ${new Date().toLocaleString()}</small></p>
                </body>
              </html>
            `);
            
            printWindow.document.close();
            printWindow.print();
            showToast('Окно печати открыто!', 'success');
          }
        </script>
      </body>
    </html>
    """
