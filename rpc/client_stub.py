import httpx

SERVER_URL = "http://127.0.0.1:8000"


def _rpc_call(procedure: str, a: int, b: int):
    url = f"{SERVER_URL}/{procedure}"

    payload = {
        "a": a,
        "b": b
    }

    response = httpx.post(url, json=payload, timeout=5.0)

    if response.status_code == 400:
        raise ValueError(response.json()["detail"])

    response.raise_for_status()

    return response.json()["result"]


def add(a: int, b: int) -> int:
    return _rpc_call("add", a, b)


def subtract(a: int, b: int) -> int:
    return _rpc_call("subtract", a, b)


def multiply(a: int, b: int) -> int:
    return _rpc_call("multiply", a, b)


def divide(a: int, b: int) -> float:
    return _rpc_call("divide", a, b)