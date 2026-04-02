import React, { useState } from "react";
import axios from "axios";
import ProbabilityChart from "./components/ProbabilityChart";
import AlgorithmSteps from "./components/AlgorithmSteps";
import SpeedupPanel from "./components/SpeedupPanel";
import CircuitDiagram from "./components/CircuitDiagram";
import "./App.css";

export interface GroverResult {
  num_qubits: number;
  target_state: string;
  num_shots: number;
  probabilities: Record<string, number>;
  counts: Record<string, number>;
  iterations: number;
  circuit_depth: number;
  circuit_diagram: string;
  algorithm_steps: AlgorithmStep[];
  speedup_info: SpeedupInfo;
  success: boolean;
}

export interface AlgorithmStep {
  step: number;
  title: string;
  description: string;
  math: string;
  gate: string;
}

export interface SpeedupInfo {
  search_space_size: number;
  classical_avg_steps: number;
  quantum_steps: number;
  speedup_factor: number;
  complexity_classical: string;
  complexity_quantum: string;
}

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

const App: React.FC = () => {
  const [numQubits, setNumQubits] = useState<number>(3);
  const [targetState, setTargetState] = useState<string>("101");
  const [numShots, setNumShots] = useState<number>(1024);
  const [result, setResult] = useState<GroverResult | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"chart" | "steps" | "circuit" | "speedup">("chart");

  const handleQubitsChange = (n: number) => {
    setNumQubits(n);
    setTargetState("0".repeat(n));
  };

  const handleTargetChange = (val: string) => {
    const cleaned = val.replace(/[^01]/g, "").slice(0, numQubits);
    setTargetState(cleaned);
  };

  const runSimulation = async () => {
    if (targetState.length !== numQubits) {
      setError(`Target state must be exactly ${numQubits} bits.`);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await axios.post<GroverResult>(`${API_BASE}/run-grover`, {
        num_qubits: numQubits,
        target_state: targetState,
        num_shots: numShots,
      });
      setResult(res.data);
      setActiveTab("chart");
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Simulation failed. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  const targetProb = result ? (result.probabilities[result.target_state] * 100).toFixed(1) : null;

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">⟨ψ|</span>
            <div className="logo-text">
              <h1>Quantum Search</h1>
              <span className="subtitle">Grover's Algorithm · Qiskit Simulator</span>
            </div>
          </div>
          <div className="header-badges">
            <span className="badge">Qiskit</span>
            <span className="badge">FastAPI</span>
            <span className="badge">React</span>
          </div>
        </div>
      </header>

      <main className="main">
        {/* Control Panel */}
        <section className="control-panel">
          <div className="panel-header">
            <h2>Algorithm Parameters</h2>
            <p>Configure the quantum search problem</p>
          </div>

          <div className="controls">
            <div className="control-group">
              <label>Number of Qubits</label>
              <div className="qubit-buttons">
                {[1, 2, 3, 4, 5, 6].map((n) => (
                  <button
                    key={n}
                    className={`qubit-btn ${numQubits === n ? "active" : ""}`}
                    onClick={() => handleQubitsChange(n)}
                  >
                    {n}
                  </button>
                ))}
              </div>
              <span className="hint">Search space: 2^{numQubits} = {2 ** numQubits} states</span>
            </div>

            <div className="control-group">
              <label>Target State (binary)</label>
              <input
                className="state-input"
                type="text"
                value={targetState}
                onChange={(e) => handleTargetChange(e.target.value)}
                placeholder={"0".repeat(numQubits)}
                maxLength={numQubits}
              />
              <span className="hint">Enter a {numQubits}-bit binary string</span>
            </div>

            <div className="control-group">
              <label>Measurement Shots: {numShots.toLocaleString()}</label>
              <input
                className="slider"
                type="range"
                min={100}
                max={8192}
                step={100}
                value={numShots}
                onChange={(e) => setNumShots(Number(e.target.value))}
              />
              <div className="slider-labels">
                <span>100</span>
                <span>8,192</span>
              </div>
            </div>
          </div>

          <button
            className={`run-btn ${loading ? "running" : ""}`}
            onClick={runSimulation}
            disabled={loading || targetState.length !== numQubits}
          >
            {loading ? (
              <><span className="spinner" /> Simulating Quantum Circuit...</>
            ) : (
              <><span className="run-icon">▶</span> Run Grover's Algorithm</>
            )}
          </button>

          {error && <div className="error-banner">⚠ {error}</div>}
        </section>

        {/* Results */}
        {result && (
          <section className="results">
            {/* Stats Row */}
            <div className="stats-row">
              <div className="stat-card highlight">
                <div className="stat-value">{targetProb}%</div>
                <div className="stat-label">Target State Probability</div>
                <div className="stat-sub">|{result.target_state}⟩</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{result.iterations}</div>
                <div className="stat-label">Grover Iterations</div>
                <div className="stat-sub">⌊π/4·√N⌋</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{result.circuit_depth}</div>
                <div className="stat-label">Circuit Depth</div>
                <div className="stat-sub">Gate layers</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{result.speedup_info.speedup_factor}×</div>
                <div className="stat-label">Quantum Speedup</div>
                <div className="stat-sub">vs classical search</div>
              </div>
            </div>

            {/* Tabs */}
            <div className="tab-bar">
              {(["chart", "steps", "speedup", "circuit"] as const).map((tab) => (
                <button
                  key={tab}
                  className={`tab-btn ${activeTab === tab ? "active" : ""}`}
                  onClick={() => setActiveTab(tab)}
                >
                  {tab === "chart" && "📊 Probability Distribution"}
                  {tab === "steps" && "🔬 Algorithm Steps"}
                  {tab === "speedup" && "⚡ Quantum Speedup"}
                  {tab === "circuit" && "🔌 Circuit Diagram"}
                </button>
              ))}
            </div>

            <div className="tab-content">
              {activeTab === "chart" && <ProbabilityChart result={result} />}
              {activeTab === "steps" && <AlgorithmSteps steps={result.algorithm_steps} />}
              {activeTab === "speedup" && <SpeedupPanel info={result.speedup_info} />}
              {activeTab === "circuit" && <CircuitDiagram diagram={result.circuit_diagram} />}
            </div>
          </section>
        )}

        {/* Landing state */}
        {!result && !loading && (
          <section className="landing-info">
            <div className="info-grid">
              <div className="info-card">
                <div className="info-icon">🔍</div>
                <h3>Quantum Search</h3>
                <p>Find a marked item in an unsorted database of N elements in O(√N) time — quadratic speedup over classical O(N).</p>
              </div>
              <div className="info-card">
                <div className="info-icon">🌀</div>
                <h3>Amplitude Amplification</h3>
                <p>The oracle marks the target with a phase flip; the diffusion operator then amplifies its probability amplitude iteratively.</p>
              </div>
              <div className="info-card">
                <div className="info-icon">⚛️</div>
                <h3>Qiskit Simulation</h3>
                <p>Real quantum circuits constructed with Qiskit, executed on the Aer statevector simulator with configurable shot counts.</p>
              </div>
            </div>
          </section>
        )}
      </main>

      <footer className="footer">
        <p>Built with Qiskit · FastAPI · React · TypeScript · Docker</p>
        <p>Demonstrates quantum amplitude amplification and O(√N) search speedup</p>
      </footer>
    </div>
  );
};

export default App;
