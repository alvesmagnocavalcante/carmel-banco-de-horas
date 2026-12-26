"""Fonte demonstrativa de dados do banco de horas.

Uma implementação futura pode substituir MockHoursService sem alterar as rotas.
Todos os valores financeiros de tempo são minutos inteiros.
"""

import json
import hmac
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "employees.json"
LOCAL_TZ = ZoneInfo("America/Sao_Paulo")
DEMO_PASSWORD = "Carmel@2026"


def format_minutes(minutes: int, signed: bool = False) -> str:
    sign = "−" if minutes < 0 else "+" if signed and minutes > 0 else ""
    absolute = abs(minutes)
    return f"{sign}{absolute // 60:02d}h {absolute % 60:02d}min"


def format_short_minutes(minutes: int, signed: bool = False) -> str:
    sign = "−" if minutes < 0 else "+" if signed and minutes > 0 else ""
    absolute = abs(minutes)
    return f"{sign}{absolute // 60:02d}h{absolute % 60:02d}"


class MockHoursService:
    def __init__(self, path: Path = DATA_FILE):
        self.path = path
        self._employees = json.loads(path.read_text(encoding="utf-8"))["employees"]

    def profiles(self) -> list[dict]:
        return [{key: person[key] for key in ("id", "username", "name", "role", "unit", "initials")} for person in self._employees]

    def authenticate(self, username: str, password: str) -> dict | None:
        if not hmac.compare_digest(password, DEMO_PASSWORD):
            return None
        normalized = username.strip().lower()
        return next((person for person in self._employees if person["username"] == normalized), None)

    def get_employee(self, employee_id: str) -> dict | None:
        return next((person for person in self._employees if person["id"] == employee_id), None)

    def dashboard(self, employee_id: str, period: str = "all") -> dict | None:
        person = self.get_employee(employee_id)
        if person is None:
            return None
        today = datetime.now(LOCAL_TZ).date()
        movements = [
            {**item, "date": today + timedelta(days=item["day_offset"])}
            for item in person["movements"]
        ]
        movements.sort(key=lambda item: item["date"])
        balance = sum(item["minutes"] for item in movements)
        positive = sum(item["minutes"] for item in movements if item["minutes"] > 0)
        negative = -sum(item["minutes"] for item in movements if item["minutes"] < 0)
        assert balance == positive - negative

        days = {"30": 30, "90": 90, "all": None}.get(period)
        if period not in ("30", "90", "all"):
            period = "all"
        cutoff = today - timedelta(days=days - 1) if days else None
        selected = [item for item in movements if cutoff is None or item["date"] >= cutoff]
        selected_positive = sum(item["minutes"] for item in selected if item["minutes"] > 0)
        selected_negative = -sum(item["minutes"] for item in selected if item["minutes"] < 0)

        # A linha do gráfico inclui o saldo anterior ao período filtrado.
        running = sum(item["minutes"] for item in movements if cutoff and item["date"] < cutoff)
        chart_labels = ["Início"]
        chart_values = [round(running / 60, 2)]
        for item in selected:
            running += item["minutes"]
            chart_labels.append(item["date"].strftime("%d/%m"))
            chart_values.append(round(running / 60, 2))

        display_movements = [
            {**item, "date_label": item["date"].strftime("%d/%m/%Y"), "time_label": format_minutes(item["minutes"], True)}
            for item in reversed(selected)
        ]
        return {
            "person": person,
            "period": period,
            "balance": balance,
            "balance_label": format_minutes(balance, True),
            "balance_tone": "positive" if balance > 0 else "negative" if balance < 0 else "neutral",
            "positive_label": format_minutes(positive),
            "negative_label": format_minutes(negative),
            "positive_short": format_short_minutes(positive),
            "negative_short": format_short_minutes(negative),
            "balance_short": format_short_minutes(balance, True),
            "period_positive_label": format_minutes(selected_positive),
            "period_negative_label": format_minutes(selected_negative),
            "period_net_label": format_minutes(selected_positive - selected_negative, True),
            "movements": display_movements,
            "chart_labels": chart_labels,
            "chart_values": chart_values,
            "updated_at": datetime.now(LOCAL_TZ).strftime("%d/%m/%Y às %H:%M:%S"),
        }
