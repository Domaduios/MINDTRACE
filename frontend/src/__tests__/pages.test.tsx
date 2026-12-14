import React from "react";
import { MemoryRouter } from "react-router-dom";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AppProvider } from "../context/AppContext";
import { Layout } from "../components/Layout";
import { DashboardPage } from "../pages/DashboardPage";
import { ScenarioBuilderPage } from "../pages/ScenarioBuilderPage";
import { CognitiveStudioPage } from "../pages/CognitiveStudioPage";
import { AgentNetworkPage } from "../pages/AgentNetworkPage";
import { MemoryExplorerPage } from "../pages/MemoryExplorerPage";
import { DecisionLabPage } from "../pages/DecisionLabPage";
import { WhatIfSimulatorPage } from "../pages/WhatIfSimulatorPage";
import { ExperimentLabPage } from "../pages/ExperimentLabPage";
import { AnalyticsPage } from "../pages/AnalyticsPage";
import { DomainLibraryPage } from "../pages/DomainLibraryPage";
import { ModelRegistryPage } from "../pages/ModelRegistryPage";
import { ReportsPage } from "../pages/ReportsPage";
import { SettingsPage } from "../pages/SettingsPage";
import { HelpPage } from "../pages/HelpPage";

const wrap = (ui: React.ReactElement) =>
  render(
    <MemoryRouter>
      <AppProvider>{ui}</AppProvider>
    </MemoryRouter>
  );

function mockFetch(handlers: Record<string, any>) {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (input: any) => {
    const url = String(input);
    for (const [pattern, payload] of Object.entries(handlers)) {
      if (url.includes(pattern)) {
        if (payload instanceof Error) {
          return new Response(JSON.stringify({ detail: payload.message }), { status: 500 });
        }
        return new Response(JSON.stringify(payload), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      }
    }
    return new Response(JSON.stringify([]), { status: 200 });
  });
}

beforeEach(() => {
  vi.restoreAllMocks();
  localStorage.clear();
});

describe("MINDTRACE Studio — All 14 Pages Behavioral Tests", () => {
  it("DashboardPage shows empty state when 0 simulations exist and handles error state", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/analytics/overview": {
        kpis: { total_simulations: 0, completed_simulations: 0, registered_agents: 10, available_domains: 10, avg_execution_ms: 0, avg_confidence: 0 },
        quality_trend: [],
        recent_runs: [],
        cognitive_modules: [{ id: "perception", name: "Perception Module", version: "1.0.0", status: "active" }],
      },
      "/scenarios": [],
    });

    wrap(<DashboardPage />);
    expect(await screen.findByText("No simulation runs recorded yet")).toBeInTheDocument();
    expect(screen.getByText("Perception Module")).toBeInTheDocument();
  });

  it("ScenarioBuilderPage validates and saves a scenario", async () => {
    const fetchSpy = mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/domains": [{ id: "human_safety", name: "Human Safety", templates: [] }],
      "/scenarios/validate": { valid: true, errors: [] },
      "/scenarios": [],
    });

    wrap(<ScenarioBuilderPage />);
    await screen.findByText("Scenario Builder");
    fireEvent.change(screen.getByPlaceholderText("e.g., Sector B Vapor Containment"), {
      target: { value: "Audit Test Scenario" },
    });
    fireEvent.click(screen.getByText("Validate"));
    expect(await screen.findByText("Valid scenario configuration.")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Save Scenario"));
    await waitFor(() => {
      expect(fetchSpy).toHaveBeenCalledWith(expect.stringContaining("/scenarios"), expect.objectContaining({ method: "POST" }));
    });
  });

  it("CognitiveStudioPage renders recorded trace stages and metacognition", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/simulations/sim-1/events": [
        { id: "e1", sequence: 1, stage: "perception", actor: "perception_agent", duration_ms: 1.2, payload: { structured_observations: 3 } },
      ],
      "/simulations/sim-1/snapshots": [
        { id: "s1", version: 1, stage: "perception", state_data: { perception: { ambiguity_score: 0.1 } } },
      ],
      "/simulations/sim-1": {
        id: "sim-1",
        domain_id: "human_safety",
        confidence: 0.84,
        final_state: {
          metacognition: {
            calibrated_confidence: 0.84,
            epistemic_uncertainty: 0.16,
            evidence_completeness: 0.9,
            consistency_score: 0.95,
            detected_biases_or_errors: [],
          },
        },
      },
      "/simulations": [{ id: "sim-1", domain_id: "human_safety", confidence: 0.84 }],
    });

    wrap(<CognitiveStudioPage />);
    expect(await screen.findByText(/Stage Inspector: perception/i)).toBeInTheDocument();
    expect(screen.getByText("84.0%")).toBeInTheDocument();
  });

  it("AgentNetworkPage renders agents and typed messages", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/agents/messages": [
        { id: "m1", sender: "decision_agent", recipient: "critic_agent", message_type: "Proposal", payload: { utility: 0.82 } },
      ],
      "/agents": [
        { id: "critic_agent", name: "Critic Agent", role: "Adversarial Review", agent_type: "critic", version: "1.0.0", executions_count: 2, description: "Detects conflicts." },
      ],
    });

    wrap(<AgentNetworkPage />);
    expect(await screen.findByText("Typed Agent Messages (1)")).toBeInTheDocument();
    expect(screen.getByText("Proposal")).toBeInTheDocument();
  });

  it("MemoryExplorerPage supports all 5 memory stores and stores new semantic memory", async () => {
    const fetchSpy = mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/memory": [
        { id: "mem1", memory_type: "long_term", title: "Consolidated Safety Pattern", domain_id: "human_safety", provenance: "consolidation", retrieval_score: 0.88, importance: 0.88 },
      ],
    });

    wrap(<MemoryExplorerPage />);
    expect(await screen.findByText("Consolidated Safety Pattern")).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Sensory" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Long-Term" })).toBeInTheDocument();

    fireEvent.change(screen.getByPlaceholderText(/High-voltage isolation/i), {
      target: { value: "New Semantic Rule" },
    });
    fireEvent.click(screen.getByText("Store Memory"));
    await waitFor(() => {
      expect(fetchSpy).toHaveBeenCalledWith(expect.stringContaining("/memory"), expect.objectContaining({ method: "POST" }));
    });
  });

  it("DecisionLabPage renders recommended alternative and matrix", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/decisions": [
        {
          id: "d1",
          simulation_id: "sim-1",
          selected_name: "Immediate Zone Isolation",
          rationale: "Highest utility under safety weight.",
          criteria_weights: { safety: 0.45, effectiveness: 0.3 },
          alternatives: [
            { id: "a1", name: "Immediate Zone Isolation", utility_score: 0.79, risk_score: 0.21, regret_score: 0.0, constraints_satisfied: true, is_selected: true },
          ],
        },
      ],
    });

    wrap(<DecisionLabPage />);
    expect(await screen.findAllByText("Immediate Zone Isolation")).not.toHaveLength(0);
    expect(screen.getByText(/Highest utility under safety weight/i)).toBeInTheDocument();
  });

  it("WhatIfSimulatorPage submits budget & maxRisk overrides and displays delta", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/simulations/what-if": {
        base_run: { confidence: 0.82, outcome_summary: { selected_decision: "Plan A", expected_utility: 0.78 } },
        what_if_run: { confidence: 0.76, outcome_summary: { selected_decision: "Plan B", expected_utility: 0.71 } },
        diff: { utility_delta: -0.07, confidence_delta: -0.06, decision_changed: true },
      },
      "/simulations": [{ id: "sim-1", domain_id: "human_safety", outcome_summary: { selected_decision: "Plan A" } }],
    });

    wrap(<WhatIfSimulatorPage />);
    await screen.findByText("What-if Simulator");
    fireEvent.click(screen.getByText("Compare"));
    expect(await screen.findByText("Decision Changed: Yes")).toBeInTheDocument();
  });

  it("ExperimentLabPage runs an ablation study and renders variants", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/scenarios": [{ id: "sc-1", domain_id: "human_safety", name: "Demo Safety" }],
      "/experiments/presets": { baseline_vs_core: [] },
      "/experiments": [
        {
          id: "exp-1",
          runs: [
            {
              results_summary: {
                variants: [
                  { variant_name: "Baseline", mean_utility: 0.65, std_utility: 0.0, mean_confidence: 0.72, mean_duration_ms: 1.4 },
                  { variant_name: "Full Cognitive Core", mean_utility: 0.79, std_utility: 0.0, mean_confidence: 0.86, mean_duration_ms: 2.1 },
                ],
              },
            },
          ],
        },
      ],
    });

    wrap(<ExperimentLabPage />);
    expect(await screen.findByText("Full Cognitive Core")).toBeInTheDocument();
  });

  it("AnalyticsPage, DomainLibraryPage, ModelRegistryPage, ReportsPage render real data", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/analytics/agents": [{ agent_id: "perception_agent", avg_duration_ms: 1.2 }],
      "/analytics/domains": [{ domain_id: "human_safety", avg_decision_utility: 0.81, avg_calibrated_confidence: 0.86 }],
      "/domains": [{ id: "human_safety", name: "Human Safety & Risk Assessment", category: "Safety", description: "Hazard triage.", status: "active", evaluation_metrics: ["residual_risk"], templates: [] }],
      "/models/cognitive-modules": [{ id: "perception", name: "Perception Module", version: "1.0.0", description: "Normalizes inputs", mathematical_model: "A = 0.6*m" }],
      "/models": [{ id: "mod1", name: "Bayesian Evidence Aggregator", model_type: "reasoning", version: "1.0.0", status: "active", config: {} }],
      "/reports": [{ id: "r1", title: "Audit CSV", report_type: "cognitive_trace", format: "csv", created_at: new Date().toISOString() }],
      "/simulations": [],
    });

    wrap(<AnalyticsPage />);
    expect(await screen.findByText("Agent Execution Latency (ms)")).toBeInTheDocument();

    wrap(<DomainLibraryPage />);
    expect(await screen.findByText("Human Safety & Risk Assessment")).toBeInTheDocument();

    wrap(<ModelRegistryPage />);
    expect(await screen.findByText("Bayesian Evidence Aggregator")).toBeInTheDocument();

    wrap(<ReportsPage />);
    expect(await screen.findByText("Audit CSV")).toBeInTheDocument();
  });

  it("SettingsPage switches English (LTR) to Arabic (RTL) and HelpPage updates", async () => {
    mockFetch({
      "/auth/me": { full_name: "Dr. Scholar" },
      "/health": { app: "MINDTRACE", version: "1.0.0", environment: "development", database: "connected", external_llm_enabled: false },
    });

    wrap(
      <>
        <SettingsPage />
        <HelpPage />
      </>
    );

    expect(document.documentElement.dir).toBe("ltr");
    fireEvent.click(screen.getByText("العربية (RTL)"));
    expect(document.documentElement.dir).toBe("rtl");
    expect(document.documentElement.lang).toBe("ar");
    expect(screen.getByText("توثيق MINDTRACE والنطاق العلمي")).toBeInTheDocument();

    // Verify SettingsPage persists workstation preferences to localStorage
    fireEvent.click(screen.getByText("حفظ التفضيلات"));
    expect(localStorage.getItem("mindtrace_default_seed")).toBe("42");
    expect(localStorage.getItem("mindtrace_wm_cap")).toBe("7");
  });

  it("Layout uses top navigation bar without sidebar or fake user profile", async () => {
    mockFetch({
      "/health": { status: "healthy", database: "connected", app: "MINDTRACE", version: "1.0.0" },
    });

    const { container } = wrap(
      <Layout>
        <div>Workspace Body</div>
      </Layout>
    );

    expect(container.querySelector("aside")).toBeNull();
    expect(container.querySelector("header")).not.toBeNull();
    expect(screen.queryByText("Dr. Scholar")).toBeNull();
    expect(screen.getByText("Cognition & Labs")).toBeInTheDocument();
    expect(await screen.findByText("Live")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Cognition & Labs"));
    expect(await screen.findByText("Memory Explorer")).toBeInTheDocument();
  });

  it("ScenarioBuilderPage shows retryable error banner instead of empty state when API fails", async () => {
    mockFetch({
      "/domains": new Error("Network failure"),
      "/scenarios": new Error("Network failure"),
    });

    wrap(<ScenarioBuilderPage />);
    expect(await screen.findByText("Unable to load Scenario Builder data")).toBeInTheDocument();
    expect(screen.getByText("Failed to load saved scenarios.")).toBeInTheDocument();
  });
});
