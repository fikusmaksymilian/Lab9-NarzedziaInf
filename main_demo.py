import json
import random
from pathlib import Path
from typing import Any

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
CONFIG = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
EXAMPLE_DATA = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}

FEBRUARY = 2
LEAP_YEAR_CYCLE = 4
OVERDUE_GRACE_DAYS = 7
MAX_ADJUSTED_VALUE = 1000
MIN_SUM = 50
MIN_PRODUCT = 5000


def load_apartments(path: str | None = "data/apartments.json") -> list[str]:
    if path is None:
        print("no path")
        return []
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    return list(data)


class RentManager:
    def __init__(
        self,
        name: str,
        apartments: list[str] | None = None,
        tenants: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[dict[str, Any]] = []
        self._last_error: str | None = None

    def add_tenant(self, tenant_id: str, tenant: dict[str, Any]) -> bool:
        if tenant_id in self.tenants:
            print("already exists")
            return False
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self, tenant_id: str, month: int, year: int, discount: float = 0
    ) -> float | None:
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total -= total * discount
        if month == FEBRUARY and year % LEAP_YEAR_CYCLE == 0:
            total += 1
        if total == 0:
            print("weird")
        self.history.append({"tenant": tenant_id, "month": month, "year": year, "total": total})
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        fee = CONFIG["late_fee"] if days > OVERDUE_GRACE_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        lines = [
            f"Tenant: {item['tenant']} Month: {item['month']} "
            f"Year: {item['year']} Total: {item['total']}\n"
            for item in self.history
        ]
        Path(output_file).write_text("".join(lines), encoding="utf-8")
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    adjusted = []
    for value in values:
        if value < 0:
            continue
        if value > MAX_ADJUSTED_VALUE:
            break
        adjusted.append(value + random.randint(-5, 5))  # noqa: S311 - losowość nie służy do kryptografii
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    return [name.strip().title() for name in names if name]


def send_request(payload: dict[str, Any], attempt: int) -> dict[str, Any]:
    if attempt == 1:
        msg = "network"
        raise ConnectionError(msg)
    return {"status": "ok", "payload": payload}


async def fake_api_call(payload: dict[str, Any], retries: int = 3) -> dict[str, Any] | None:
    response = None
    for attempt in range(retries):
        try:
            response = send_request(payload, attempt)
            break
        except ConnectionError:
            response = {"status": "error"}
    return response


def pretty_print_tenants(tenants: dict[str, Any]) -> None:
    for key, value in tenants.items():
        print(key, value)


def is_valid_triple(x: int, y: int, z: int) -> bool:
    all_positive = x > 0 and y > 0 and z > 0
    all_different = len({x, y, z}) == len((x, y, z))
    return all_positive and all_different and x + y + z > MIN_SUM and x * y * z > MIN_PRODUCT


def do_many_things(
    values: tuple[int, int, int] = (10, 20, 30), *, uppercase: bool = True
) -> dict[Any, Any]:
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[Any, Any] = {index: number * number for index, number in enumerate(numbers)}

    for name in names:
        output[name] = name.upper() if uppercase else name.lower()

    if is_valid_triple(*values):
        print("complex condition met")

    for item in [1, 2, 3]:
        print(item)

    return output


def parse_amount(amount: str) -> float:
    try:
        return float(amount.replace("PLN", "").strip())
    except ValueError as error:
        print("parse error", error)
        return 0


def dead_code_example(x: float) -> str:
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things((12, 25, 30), uppercase=True))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
