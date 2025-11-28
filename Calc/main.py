from typing import Dict, List, Any

# Эталонные данные (пример — часть из твоего документа)
recommendations: Dict[str, List[Dict[str, Any]]] = {
    "ERP": [
        {"users": 20, "cpu": 4, "ram": 32, "iops": 1500},
        {"users": 50, "cpu": 8, "ram": 96, "iops": 3000},
        {"users": 70, "cpu": 12, "ram": 132, "iops": 4000},
        {"users": 100, "cpu": 16, "ram": 192, "iops": 6000},
        {"users": 150, "cpu": 36, "ram": 352, "iops": 18000},
        {"users": 250, "cpu": 40, "ram": 464, "iops": 15000},
        {"users": 300, "cpu": 48, "ram": 580, "iops": 30000},
        {"users": 500, "cpu": 80, "ram": 768, "iops": 30000},
        {"users": 700, "cpu": 112, "ram": 1300, "iops": 42000},
        {"users": 800, "cpu": 128, "ram": 1536, "iops": 48000},
    ],
    "Бухгалтерия": [
        {"users": 40, "cpu": 4, "ram": 20, "iops": 3000},
        {"users": 50, "cpu": 4, "ram": 24, "iops": 3000},
        {"users": 70, "cpu": 8, "ram": 32, "iops": 4000},
        {"users": 150, "cpu": 12, "ram": 64, "iops": 9000},
        {"users": 200, "cpu": 16, "ram": 84, "iops": 12000},
        {"users": 500, "cpu": 20, "ram": 204, "iops": 30000},
    ],
    "Документооборот": [
        {"users": 30, "cpu": 2, "ram": 16, "iops": 2500},
        {"users": 2000, "cpu": 80, "ram": 804, "iops": 80000},
    ],
}

CPU_FREQ = "≥3.2 ГГц"


def interpolate(val1: Dict[str, Any], val2: Dict[str, Any], users: int) -> Dict[str, Any]:
    """Линейная интерполяция между двумя точками"""
    u1, u2 = val1["users"], val2["users"]
    ratio = (users - u1) / (u2 - u1)

    cpu = round(val1["cpu"] + (val2["cpu"] - val1["cpu"]) * ratio)
    ram = round(val1["ram"] + (val2["ram"] - val1["ram"]) * ratio)
    iops = round(val1["iops"] + (val2["iops"] - val1["iops"]) * ratio)

    return {"users": users, "cpu": cpu, "ram": ram, "iops": iops}


def scale_up(last: Dict[str, Any], users: int) -> Dict[str, Any]:
    """Масштабирование за пределами эталонных данных"""
    factor = users / last["users"]

    cpu = round(last["cpu"] * factor)
    ram = round(last["ram"] * factor)
    iops = round(last["iops"] * (factor ** 1.1))  # IOPS растёт быстрее

    return {"users": users, "cpu": cpu, "ram": ram, "iops": iops}


def get_recommendation(config: str, users: int) -> Dict[str, Any]:
    if config not in recommendations:
        raise ValueError(f"Конфигурация '{config}' пока не поддерживается")

    recs = sorted(recommendations[config], key=lambda x: x["users"])

    # Точное совпадение
    for rec in recs:
        if users == rec["users"]:
            return rec

    # Между диапазонами → интерполяция
    for i in range(len(recs) - 1):
        if recs[i]["users"] < users < recs[i + 1]["users"]:
            return interpolate(recs[i], recs[i + 1], users)

    # Больше максимума → масштабируем
    if users > recs[-1]["users"]:
        return scale_up(recs[-1], users)

    # Меньше минимума → берём минимальные требования
    return recs[0]


def format_spec(config: str, users: int) -> str:
    rec = get_recommendation(config, users)

    # Особые условия
    extra = []
    if users > 150:
        extra.append("Рекомендуется разделять сервер приложений и сервер SQL")
    if users > 300:
        extra.append("Желателен кластер 1С")
    if config == "Документооборот" and users > 500:
        extra.append("Учесть объём файлового хранилища (сотни ГБ и более)")

    spec = f"""
📌 Рекомендации для {config} ({users} пользователей):

🖥 CPU: {rec['cpu']} ядер {CPU_FREQ}
💾 RAM: {rec['ram']} ГБ
📂 Диски (IOPS): ~ {rec['iops']}

⚙️ Дополнительно:
- Использовать SSD/NVMe
- RAID10 для базы данных
- Резервные копии — на отдельные HDD
- Сеть: от 1 Гбит/с (16 Гбит/с при кластере)

{"\n".join("• " + e for e in extra) if extra else "• Специальные условия не требуются"}
    """
    return spec.strip()


# === Примеры использования ===
print(format_spec("ERP", 120))
print(format_spec("Бухгалтерия", 60))
print(format_spec("Документооборот", 1500))
print(format_spec("ERP", 1200))  # вне диапазона
