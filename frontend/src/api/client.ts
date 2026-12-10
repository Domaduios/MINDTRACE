const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem("mindtrace_token");
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      message = body?.error?.message || body?.detail || message;
    } catch {
      // ignore parse error
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<any>("/health"),
  demoLogin: () => request<any>("/auth/demo-login", { method: "POST" }),
  me: () => request<any>("/auth/me"),

  // Domains & Templates
  getDomains: () => request<any[]>("/domains"),
  getTemplates: (domainId?: string) =>
    request<any[]>(domainId ? `/domains/templates?domain_id=${domainId}` : "/domains/templates"),

  // Scenarios
  getScenarios: (domainId?: string) =>
    request<any[]>(domainId ? `/scenarios?domain_id=${domainId}` : "/scenarios"),
  createScenario: (payload: any) =>
    request<any>("/scenarios", { method: "POST", body: JSON.stringify(payload) }),
  validateScenario: (payload: any) =>
    request<{ valid: boolean; errors: string[] }>("/scenarios/validate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  duplicateScenario: (id: string) =>
    request<any>(`/scenarios/${id}/duplicate`, { method: "POST" }),
  deleteScenario: (id: string) =>
    request<any>(`/scenarios/${id}`, { method: "DELETE" }),

  // Simulations
  getSimulations: (limit = 50) => request<any[]>(`/simulations?limit=${limit}`),
  runSimulation: (payload: {
    scenario_id: string;
    random_seed?: number;
    parameter_overrides?: Record<string, any>;
  }) => request<any>("/simulations/run", { method: "POST", body: JSON.stringify(payload) }),
  getSimulation: (id: string) => request<any>(`/simulations/${id}`),
  replaySimulation: (id: string) =>
    request<any>(`/simulations/${id}/replay`, { method: "POST" }),
  getSimulationEvents: (id: string) => request<any[]>(`/simulations/${id}/events`),
  getSimulationSnapshots: (id: string) => request<any[]>(`/simulations/${id}/snapshots`),
  getSimulationMessages: (id: string) => request<any[]>(`/simulations/${id}/messages`),
  getSimulationExecutions: (id: string) => request<any[]>(`/simulations/${id}/executions`),
  runWhatIf: (payload: any) =>
    request<any>("/simulations/what-if", { method: "POST", body: JSON.stringify(payload) }),

  // Agents
  getAgents: () => request<any[]>("/agents"),
  getAgentDetail: (id: string) => request<any>(`/agents/${id}`),
  getRecentMessages: (limit = 50) => request<any[]>(`/agents/messages?limit=${limit}`),

  // Memory
  getMemories: (params?: { memory_type?: string; domain_id?: string; q?: string }) => {
    const sp = new URLSearchParams();
    if (params?.memory_type) sp.set("memory_type", params.memory_type);
    if (params?.domain_id) sp.set("domain_id", params.domain_id);
    if (params?.q) sp.set("q", params.q);
    const qs = sp.toString();
    return request<any[]>(qs ? `/memory?${qs}` : "/memory");
  },
  createMemory: (payload: any) =>
    request<any>("/memory", { method: "POST", body: JSON.stringify(payload) }),
  deleteMemory: (id: string) =>
    request<any>(`/memory/${id}`, { method: "DELETE" }),

  // Decisions
  getDecisions: (simulationId?: string) =>
    request<any[]>(simulationId ? `/decisions?simulation_id=${simulationId}` : "/decisions"),

  // Experiments
  getExperiments: () => request<any[]>("/experiments"),
  getExperimentPresets: () => request<Record<string, any[]>>("/experiments/presets"),
  createAndRunExperiment: (payload: any) =>
    request<any>("/experiments", { method: "POST", body: JSON.stringify(payload) }),

  // Analytics
  getOverview: () => request<any>("/analytics/overview"),
  getAgentMetrics: () => request<any[]>("/analytics/agents"),
  getDomainMetrics: () => request<any[]>("/analytics/domains"),

  // Models
  getModels: () => request<any[]>("/models"),
  getCognitiveModules: () => request<any[]>("/models/cognitive-modules"),

  // Reports
  getReports: () => request<any[]>("/reports"),
  generateReport: (payload: any) =>
    request<any>("/reports/generate", { method: "POST", body: JSON.stringify(payload) }),
  reportDownloadUrl: (id: string) => `${API_BASE}/reports/${id}/download`,
};
