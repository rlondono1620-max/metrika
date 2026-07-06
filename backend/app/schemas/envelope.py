from typing import Any


def ok(data: Any) -> dict:
    """Envuelve toda respuesta exitosa en {"data": ...}, igual que el
    contrato de docs/05-api-backend-metria.md (y el de la propia Apify API)."""
    return {"data": data}
