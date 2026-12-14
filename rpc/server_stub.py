from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import calculator

app = FastAPI()

class RPCRequest(BaseModel):
    a: int
    b: int

@app.post("/add")
def add_stub(request: RPCRequest):
    result = calculator.add(request.a, request.b)
    return {"result": result}

@app.post("/subtract")
def subtract_stub(request: RPCRequest):
    result = calculator.subtract(request.a, request.b)
    return {"result": result}

@app.post("/multiply")
def multiply_stub(request: RPCRequest):
    result = calculator.multiply(request.a, request.b)
    return {"result": result}

@app.post("/divide")
def divide_stub(request: RPCRequest):
    try:
        result = calculator.divide(request.a, request.b)
        return {"result": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
