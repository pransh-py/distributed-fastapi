# Distributed Systems with FastAPI

I'm learning distributed systems by building small simulations in Python. For my first experiment, I wanted to see what happens between calling `add(10, 20)` in one process and getting `30` back from another.

## 01 · Remote procedure calls

I built a calculator with four operations and wrote both RPC stubs by hand. The client and server run in separate processes on the same machine. They exchange JSON over HTTP.

```python
from client_stub import add

print(add(10, 20))  # 30
```

The import is the key. The client calls a local function in `client_stub.py`, but the addition happens in `calculator.py` on the server.

### Follow one call

```text
Client process                              Server process

client.py                                   calculator.py
    | add(10, 20)                               ^ add(10, 20)
    v                                           |
client_stub.py  -- POST /add {"a":10,"b":20} --> server_stub.py
                <-- 200 OK   {"result":30} ----
```

1. [client.py](rpc/client.py) calls `add(10, 20)` and waits for a result. Each call finishes before the next one starts.
2. [client_stub.py](rpc/client_stub.py) uses `_rpc_call` to build the URL and asks HTTPX to encode the arguments as JSON. Packaging the arguments for transmission is called **marshalling**.
3. [server_stub.py](rpc/server_stub.py) uses FastAPI and the Pydantic `RPCRequest` model to decode and validate the two integers. This is the **unmarshalling** step.
4. [calculator.py](rpc/calculator.py) adds the numbers and returns `30`. FastAPI sends back `{"result": 30}`, and the client stub extracts the number for the caller.

### Run it locally

I tested these commands with Python 3.14 on macOS. Start both terminals in the repository root.

**Terminal 1 — install the dependencies and start the server**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn server_stub:app --app-dir rpc --reload
```

Leave this terminal running. You can also send requests from [Swagger UI](http://127.0.0.1:8000/docs) and watch the access logs here.

**Terminal 2 — run the client**

```bash
source .venv/bin/activate
python rpc/client.py
```

Expected output

```text
Addition: 30
Subtraction: -10
Multiplication: 200
Division: 5.0
Remote procedure error: Cannot divide by zero.
```

### What happens when a call fails?

The last call deliberately divides by zero. Compare the last two requests in the server log. Both reach the same endpoint, but they produce different responses.

| Call | Server response | What the client sees |
| --- | --- | --- |
| `divide(10, 2)` | HTTP 200 · `{"result": 5.0}` | The value `5.0` |
| `divide(10, 0)` | HTTP 400 · `{"detail": "Cannot divide by zero."}` | A local `ValueError` with the same message |

The original exception stays in the server process. The server stub catches it and sends its message over HTTP. The client stub reads that message and raises a new exception.

**Try a connection failure.** Stop the server with Ctrl+C in Terminal 1 and run the client again. It prints `Unable to connect to the server.` This time the calculator never receives the request.

A **timeout** is more ambiguous. The client sets a five-second timeout on HTTPX network operations. If it times out waiting for a response, the server may already have finished the calculation. That uncertainty matters when deciding whether to retry a procedure that changes data.
