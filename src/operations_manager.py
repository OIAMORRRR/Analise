"""Operations manager for storing and retrieving betting method operations."""
from __future__ import annotations

import json
import pathlib
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional

DEFAULT_DATA_DIR = pathlib.Path(__file__).resolve().parents[1] / "data"
DEFAULT_DATA_FILE = DEFAULT_DATA_DIR / "operations.json"


@dataclass
class Operation:
    """Represents a saved operation for a betting method."""

    name: str
    method: str
    investment: float
    accounts: int
    potential_return: float
    max_loss: float
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat(timespec="seconds"))
    notes: Optional[str] = None

    @property
    def roi(self) -> float:
        """Return on investment as a decimal fraction."""
        if self.investment == 0:
            return 0.0
        return (self.potential_return - self.investment) / self.investment

    @property
    def risk_reward_ratio(self) -> Optional[float]:
        """Potential return compared to maximum loss."""
        if self.max_loss == 0:
            return None
        return (self.potential_return - self.investment) / self.max_loss

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "Operation":
        """Create an :class:`Operation` instance from a dictionary."""
        return cls(**payload)


class OperationStore:
    """Handles persistence of operations to a JSON file."""

    def __init__(self, data_file: pathlib.Path = DEFAULT_DATA_FILE) -> None:
        self.data_file = data_file
        self.data_file.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> List[Operation]:
        if not self.data_file.exists():
            return []
        with self.data_file.open("r", encoding="utf-8") as fh:
            payload = json.load(fh)
        operations: Iterable[Dict[str, Any]] = payload.get("operations", [])
        return [Operation.from_dict(item) for item in operations]

    def save(self, operations: Iterable[Operation]) -> None:
        serialisable = {"operations": [asdict(op) for op in operations]}
        with self.data_file.open("w", encoding="utf-8") as fh:
            json.dump(serialisable, fh, indent=2, ensure_ascii=False)

    def add_operation(self, operation: Operation) -> Operation:
        operations = self.load()
        operations.append(operation)
        self.save(operations)
        return operation

    def find_by_name(self, name: str) -> Optional[Operation]:
        name_lower = name.casefold()
        for operation in self.load():
            if operation.name.casefold() == name_lower:
                return operation
        return None


def format_operation(operation: Operation) -> Dict[str, Any]:
    """Return a dictionary containing formatted fields for display purposes."""
    roi_percentage = operation.roi * 100
    risk_reward = operation.risk_reward_ratio
    return {
        "Nome": operation.name,
        "Método": operation.method,
        "Investimento": f"R$ {operation.investment:,.2f}",
        "Contas": operation.accounts,
        "Retorno Potencial": f"R$ {operation.potential_return:,.2f}",
        "Perda Máxima": f"R$ {operation.max_loss:,.2f}",
        "ROI": f"{roi_percentage:.2f}%",
        "Risco x Recompensa": "-" if risk_reward is None else f"{risk_reward:.2f}",
        "Criado em": operation.created_at,
        "Notas": operation.notes or "-",
    }


def tabulate_operations(operations: Iterable[Operation]) -> str:
    """Return a table-like string with the stored operations."""
    operations = list(operations)
    if not operations:
        return "Nenhuma operação cadastrada. Utilize o comando 'add' para criar uma nova operação."

    rows = [format_operation(operation) for operation in operations]
    headers = list(rows[0].keys())
    column_widths = {header: max(len(str(row[header])) for row in rows) for header in headers}

    def render_row(row: Dict[str, Any]) -> str:
        return " | ".join(str(row[header]).ljust(column_widths[header]) for header in headers)

    header_line = render_row({header: header for header in headers})
    separator_line = "-+-".join("-" * column_widths[header] for header in headers)
    body_lines = [render_row(row) for row in rows]
    return "\n".join([header_line, separator_line, *body_lines])