from __future__ import annotations

import re
from typing import Any, Iterable

_OPS = {
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
    "gt": lambda a, b: a > b,
    "ge": lambda a, b: a >= b,
    "lt": lambda a, b: a < b,
    "le": lambda a, b: a <= b,
}

_CONTAINS_RE = re.compile(r"^contains\((\w+),'([^']*)'\)$", re.IGNORECASE)

def _try_parse_number(value: str) -> Any:
    # intenta int o float; si no, deja string
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value

def _normalize_value(raw: str) -> Any:
    raw = raw.strip()
    # 'text'
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1]
    low = raw.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low == "null":
        return None
    return _try_parse_number(raw)

def _get_field(item: dict[str, Any], field: str) -> Any:
    return item.get(field)

def apply_odata_like(items: Iterable[dict[str, Any]], query: dict[str, str]) -> list[dict[str, Any]]:
    result = list(items)

    # ---- $filter ----
    flt = query.get("$filter")
    if flt:
        flt = flt.strip()

        # contains(field,'text')
        m = _CONTAINS_RE.match(flt)
        if m:
            field = m.group(1)
            needle = m.group(2).lower()

            def pred(it: dict[str, Any]) -> bool:
                v = _get_field(it, field)
                if v is None:
                    return False
                return str(v).lower().find(needle) != -1

            result = [it for it in result if pred(it)]
        else:
            # simple: field op value
            parts = flt.split()
            if len(parts) != 3:
                raise ValueError("Formato $filter inválido. Usa: field op value o contains(field,'text')")

            field, op, raw_value = parts
            op = op.lower()
            if op not in _OPS:
                raise ValueError(f"Operador $filter no soportado: {op}")

            value = _normalize_value(raw_value)

            def pred(it: dict[str, Any]) -> bool:
                left = _get_field(it, field)
                # intenta comparar números si ambos parecen números
                try:
                    return _OPS[op](left, value)
                except TypeError:
                    return False

            result = [it for it in result if pred(it)]

    # ---- $orderby ----
    orderby = query.get("$orderby")
    if orderby:
        tokens = orderby.strip().split()
        field = tokens[0]
        desc = len(tokens) > 1 and tokens[1].lower() == "desc"
        result.sort(key=lambda it: (_get_field(it, field) is None, _get_field(it, field)), reverse=desc)

    # ---- $skip / $top ----
    skip_raw = query.get("$skip")
    top_raw = query.get("$top")

    skip = int(skip_raw) if skip_raw else 0
    top = int(top_raw) if top_raw else None

    if skip < 0:
        skip = 0
    if top is not None and top < 0:
        top = None

    if skip:
        result = result[skip:]
    if top is not None:
        result = result[:top]

    # ---- $select ----
    select = query.get("$select")
    if select:
        fields = [f.strip() for f in select.split(",") if f.strip()]
        result = [{k: it.get(k) for k in fields} for it in result]

    return result
