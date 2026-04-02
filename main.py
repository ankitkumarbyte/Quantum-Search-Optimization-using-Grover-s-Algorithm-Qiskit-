from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn

from grover import run_grover_simulation, get_circuit_diagram, get_algorithm_steps

app = FastAPI(
    title="Quantum Search Optimization API",
    description="Grover's Algorithm simulation powered by Qiskit",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GroverRequest(BaseModel):
    num_qubits: int = Field(..., ge=1, le=6, description="Number of qubits (1-6)")
    target_state: str = Field(..., description="Binary string representing the target state")
    num_shots: Optional[int] = Field(default=1024, ge=100, le=8192)


class GroverResponse(BaseModel):
    num_qubits: int
    target_state: str
    num_shots: int
    probabilities: dict
    counts: dict
    iterations: int
    circuit_depth: int
    circuit_diagram: str
    algorithm_steps: list
    speedup_info: dict
    success: bool


@app.get("/")
def root():
    return {
        "message": "Quantum Search Optimization Platform",
        "algorithm": "Grover's Search Algorithm",
        "framework": "Qiskit",
        "endpoints": ["/run-grover", "/circuit-info", "/docs"]
    }


@app.post("/run-grover", response_model=GroverResponse)
def run_grover(req: GroverRequest):
    if len(req.target_state) != req.num_qubits:
        raise HTTPException(
            status_code=400,
            detail=f"Target state length ({len(req.target_state)}) must match num_qubits ({req.num_qubits})"
        )
    if not all(c in "01" for c in req.target_state):
        raise HTTPException(status_code=400, detail="Target state must be a binary string (only 0s and 1s)")

    try:
        result = run_grover_simulation(
            num_qubits=req.num_qubits,
            target_state=req.target_state,
            num_shots=req.num_shots
        )
        diagram = get_circuit_diagram(req.num_qubits, req.target_state)
        steps = get_algorithm_steps(req.num_qubits, req.target_state)

        n = 2 ** req.num_qubits
        classical_avg = n / 2
        quantum_iterations = result["iterations"]
        speedup = classical_avg / quantum_iterations if quantum_iterations > 0 else 1

        return GroverResponse(
            num_qubits=req.num_qubits,
            target_state=req.target_state,
            num_shots=req.num_shots,
            probabilities=result["probabilities"],
            counts=result["counts"],
            iterations=result["iterations"],
            circuit_depth=result["circuit_depth"],
            circuit_diagram=diagram,
            algorithm_steps=steps,
            speedup_info={
                "search_space_size": n,
                "classical_avg_steps": classical_avg,
                "quantum_steps": quantum_iterations,
                "speedup_factor": round(speedup, 2),
                "complexity_classical": f"O(N) = O({n})",
                "complexity_quantum": f"O(√N) = O({round(n**0.5, 2)})"
            },
            success=True
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/circuit-info")
def circuit_info(num_qubits: int = 3, target_state: str = "101"):
    if len(target_state) != num_qubits:
        raise HTTPException(status_code=400, detail="Target state length must match num_qubits")
    diagram = get_circuit_diagram(num_qubits, target_state)
    steps = get_algorithm_steps(num_qubits, target_state)
    return {"circuit_diagram": diagram, "algorithm_steps": steps}


@app.get("/health")
def health():
    return {"status": "healthy", "service": "quantum-grover-api"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
