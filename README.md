# ⟨ψ| Quantum Search Optimization Platform

> Grover's Algorithm simulation with full-stack visualization — Qiskit · FastAPI · React · Docker

[![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python)](https://python.org)
[![Qiskit](https://img.shields.io/badge/Qiskit-1.2.4-6929C4?style=flat-square&logo=ibm)](https://qiskit.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5-3178C6?style=flat-square&logo=typescript)](https://www.typescriptlang.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker)](https://docker.com)

---

## Overview

A full-stack application to **simulate, visualize, and teach Grover's quantum search algorithm** using real quantum circuits built with Qiskit. The platform demonstrates the quadratic speedup of quantum search — **O(√N)** vs classical **O(N)** — through an interactive browser interface backed by a FastAPI simulation engine.

**Key Concepts Demonstrated:**
- Quantum oracle construction (phase kickback)
- Diffusion operator (inversion about the mean / amplitude amplification)
- Optimal iteration count derivation (`k = ⌊π/4 · √N⌋`)
- Measurement statistics and probability distribution visualization
- Quantum vs. classical complexity comparison

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      User Browser                        │
│                                                          │
│   ┌─────────────────────────────────────────────────┐   │
│   │         React Frontend (TypeScript)             │   │
│   │                                                  │   │
│   │  ┌──────────────┐  ┌──────────────────────────┐ │   │
│   │  │ Control Panel│  │  Probability Chart        │ │   │
│   │  │ · Qubits     │  │  (Chart.js bar chart)    │ │   │
│   │  │ · Target     │  ├──────────────────────────┤ │   │
│   │  │ · Shots      │  │  Algorithm Steps Panel   │ │   │
│   │  └──────────────┘  ├──────────────────────────┤ │   │
│   │                    │  Quantum Speedup Analysis │ │   │
│   │                    ├──────────────────────────┤ │   │
│   │                    │  ASCII Circuit Diagram    │ │   │
│   │                    └──────────────────────────┘ │   │
│   └───────────────────────┬─────────────────────────┘   │
│                           │  REST API (axios)            │
└───────────────────────────┼─────────────────────────────┘
                            │ POST /run-grover
                            ▼
┌─────────────────────────────────────────────────────────┐
│           FastAPI Backend (Python 3.11)                  │
│                                                          │
│   ┌─────────────────────────────────────────────────┐   │
│   │                  grover.py                       │   │
│   │                                                  │   │
│   │  build_oracle()      → Phase flip |target⟩      │   │
│   │  build_diffusion()   → 2|ψ⟩⟨ψ| - I             │   │
│   │  build_grover_circuit() → Full circuit assembly  │   │
│   │  run_grover_simulation() → Qiskit Aer execution  │   │
│   └─────────────────────────────────────────────────┘   │
│                          │                               │
│                          ▼                               │
│                   Qiskit AerSimulator                    │
│              (Statevector / QASM simulation)             │
└─────────────────────────────────────────────────────────┘
```

---

## Features

| Feature | Description |
|---|---|
| ✅ Quantum circuit simulation | Real Grover circuits built with Qiskit, executed on AerSimulator |
| ✅ Dynamic API-based execution | `POST /run-grover` returns full measurement statistics |
| ✅ Interactive visualization | React dashboard with probability bar charts (Chart.js) |
| ✅ Adjustable problem size | 1–6 qubits (2–64 search space states) |
| ✅ Educational step panel | Expandable step-by-step breakdown with LaTeX-style math |
| ✅ Quantum speedup analysis | Visual comparison of O(N) vs O(√N) with speedup factor |
| ✅ Circuit diagram viewer | ASCII circuit diagram rendered directly from Qiskit |
| ✅ Dockerized deployment | One-command startup with docker-compose |

---

## Quick Start

### Prerequisites
- [Docker](https://docs.docker.com/get-docker/) and Docker Compose

### Run with Docker (Recommended)

```bash
git clone https://github.com/YOUR_USERNAME/quantum-grover-platform.git
cd quantum-grover-platform

docker-compose up --build
```

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs (Swagger):** http://localhost:8000/docs

---

### Run Locally (Development)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
REACT_APP_API_URL=http://localhost:8000 npm start
```

---

## API Reference

### `POST /run-grover`

Execute a Grover's algorithm simulation.

**Request:**
```json
{
  "num_qubits": 3,
  "target_state": "101",
  "num_shots": 1024
}
```

**Response:**
```json
{
  "num_qubits": 3,
  "target_state": "101",
  "num_shots": 1024,
  "probabilities": { "000": 0.01, "001": 0.02, ..., "101": 0.96 },
  "counts": { "101": 980, ... },
  "iterations": 2,
  "circuit_depth": 18,
  "circuit_diagram": "...",
  "algorithm_steps": [...],
  "speedup_info": {
    "search_space_size": 8,
    "classical_avg_steps": 4,
    "quantum_steps": 2,
    "speedup_factor": 2.0,
    "complexity_classical": "O(N) = O(8)",
    "complexity_quantum": "O(√N) = O(2.83)"
  },
  "success": true
}
```

### `GET /circuit-info`

Returns the circuit diagram and algorithm steps without running a simulation.

### `GET /docs`

Interactive Swagger UI with full API documentation.

---

## Algorithm Deep Dive

Grover's algorithm solves the **unstructured search problem**: given a function `f: {0,1}^n → {0,1}` that returns 1 for exactly one input (the "marked" item), find that item.

### Classical vs Quantum Complexity

| Approach | Complexity | Steps for N=64 |
|---|---|---|
| Classical (random) | O(N) | ~32 average |
| Classical (exhaustive) | O(N) | 64 worst case |
| **Grover's Algorithm** | **O(√N)** | **~6 guaranteed** |

### Circuit Structure

```
Step 1: Initialize uniform superposition
|0⟩^⊗n ──[H]^⊗n──► (1/√N) Σ|x⟩

Step 2 (×k iterations):
  ──[Oracle Uf]──[Diffusion D]──

Step 3: Measure
  ──[M]──
```

**Oracle:** Encodes `f` as a phase flip — `|target⟩ → -|target⟩`

**Diffusion operator:** `D = 2|ψ⟩⟨ψ| - I` (inversion about the mean)

**Optimal iterations:** `k = ⌊π/4 · √N⌋`

**Success probability:** `P(target) = sin²((2k+1) · arcsin(1/√N)) ≈ 1`

---

## Tech Stack

| Layer | Technology |
|---|---|
| Quantum Simulation | [Qiskit 1.2](https://qiskit.org) + Qiskit Aer |
| Backend Framework | [FastAPI 0.115](https://fastapi.tiangolo.com) |
| Backend Runtime | Python 3.11 |
| Frontend Framework | [React 18](https://react.dev) + TypeScript 5 |
| Data Visualization | [Chart.js 4](https://chartjs.org) + react-chartjs-2 |
| HTTP Client | Axios |
| Infrastructure | Docker + Docker Compose |
| Quantum Concepts | Linear Algebra, Probability Theory, Quantum State Transformations |

---

## Project Structure

```
quantum-grover-platform/
├── backend/
│   ├── main.py           # FastAPI app + endpoints
│   ├── grover.py         # Qiskit quantum circuit implementation
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.tsx                          # Main application + state
│   │   ├── App.css                          # Global styles
│   │   └── components/
│   │       ├── ProbabilityChart.tsx         # Bar chart visualization
│   │       ├── AlgorithmSteps.tsx           # Expandable step panel
│   │       ├── SpeedupPanel.tsx             # Complexity comparison
│   │       └── CircuitDiagram.tsx           # ASCII circuit viewer
│   ├── public/
│   ├── package.json
│   ├── nginx.conf
│   └── Dockerfile
└── docker-compose.yml
```

---

## Screenshots

> After running a 3-qubit simulation searching for state `|101⟩`:
>
> - **Probability Distribution:** |101⟩ dominates with ~97% probability
> - **Algorithm Steps:** Interactive walkthrough of oracle → diffusion → measurement
> - **Speedup Analysis:** 2× quantum speedup shown visually
> - **Circuit Diagram:** Qiskit-generated ASCII gate layout

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## References

- [Grover, L.K. (1996). A fast quantum mechanical algorithm for database search](https://arxiv.org/abs/quant-ph/9605043)
- [Qiskit Textbook — Grover's Algorithm](https://learning.quantum.ibm.com/tutorial/grovers-algorithm)
- [Nielsen & Chuang — Quantum Computation and Quantum Information (Ch. 6)](https://www.cambridge.org/quantum)
