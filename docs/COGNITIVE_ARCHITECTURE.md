# MINDTRACE — Cognitive & Multi-Agent Architecture

## 1. Shared Cognitive State (`backend/cognitive/state.py`)
All modules and agents mutate a single versioned `CognitiveState` Pydantic v2 contract capturing raw observations, structured perception, attention weights, 5-store memory state, Bayesian beliefs/hypotheses, computational affective state, candidate plans, MCDA alternatives, learning deltas, metacognitive calibration, Critic findings, and recorded conflicts. Every stage increments `state.version` and persists a `CognitiveSnapshot`.

## 2. The Nine Cognitive Modules
1. **Perception (`perception.py`)**: Normalizes severity/urgency/reliability, extracts entities, detects missing values, computes ambiguity `A = 0.6*missing_ratio + 0.4*(1 - mean_reliability)`.
2. **Attention (`attention.py`)**: Computes goal-weighted salience `S_i`, selects top-`k` observations, suppresses distractors, computes Shannon entropy `H`.
3. **Memory (`memory.py`)**: Separates Sensory Buffer, Working Memory (`cap=7`), Episodic, Semantic, and Consolidated Long-Term Memory (`R_m = 0.50*rel + 0.30*rec + 0.20*imp`).
4. **Reasoning (`reasoning.py`)**: Performs reliability-damped Bayesian odds updates `O(H|E)`, triggers domain rules, ranks hypotheses, and detects contradictions.
5. **Emotion & Motivation (`emotion.py`)**: Computational appraisal abstraction (`valence`, `arousal`, `urgency`, `risk_aversion_modifier`); explicitly toggleable for ablation.
6. **Planning (`planning.py`)**: Generates multi-step candidate plans with dependencies, costs, obstacles, and budget-aware replanning.
7. **Decision-Making (`decision.py`)**: Evaluates alternatives via MCDA weighted criteria, affective risk penalty, hard constraints, and minimax regret.
8. **Learning (`learning.py`)**: Processes outcome scores and external feedback (`POST /simulations/{id}/feedback`), updating `learning_delta` and propagating `previous_performance` to subsequent domain runs.
9. **Metacognition (`metacognition.py`)**: Calibrates confidence, estimates epistemic uncertainty (`1 - conf`), monitors consistency, and flags biases/missing evidence.

## 3. Ten-Agent Orchestration Pipeline
```mermaid
flowchart LR
  Coord[CoordinatorAgent] --> Perc[PerceptionAgent]
  Perc -->|Observation| Att[AttentionAgent]
  Att -->|Response| Mem[MemoryAgent]
  Mem -->|Evidence| Reas[ReasoningAgent]
  Reas -->|Evidence| Aff[EmotionMotivationModule]
  Aff --> Plan[PlanningAgent]
  Plan -->|Proposal| Sim[SimulationAgent]
  Sim -->|Response| Dec[DecisionAgent]
  Dec -->|Proposal| Crit[CriticAgent]
  Crit -->|Conflict -> Replan| Plan
  Crit -->|Approval/Critique| Learn[LearningAgent]
  Learn -->|Response| Meta[Coordinator + Metacognition]
```
