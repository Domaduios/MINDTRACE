import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  Brain,
  CheckCircle2,
  Clock,
  Cpu,
  Layers,
  Play,
  Sparkles,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";
import { NeuralBrainLogo } from "../components/NeuralBrainLogo";

export const DashboardPage: React.FC = () => {
  const { t, setActiveSimulationId, notify } = useApp();
  const navigate = useNavigate();
  const [overview, setOverview] = useState<any>(null);
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [runningFirst, setRunningFirst] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const [ov, sc] = await Promise.all([api.getOverview(), api.getScenarios()]);
      setOverview(ov);
      setScenarios(sc);
    } catch (err: any) {
      notify("error", err.message || "Failed to load dashboard");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleRunDemoSimulation = async () => {
    if (!scenarios.length) {
      navigate("/scenarios");
      return;
    }
    setRunningFirst(true);
    try {
      const run = await api.runSimulation({ scenario_id: scenarios[0].id, random_seed: 42 });
      setActiveSimulationId(run.id);
      notify("success", `Simulation completed: ${run.outcome_summary?.selected_decision}`);
      await load();
    } catch (err: any) {
      notify("error", err.message);
    } finally {
      setRunningFirst(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 text-[#94A3B8] text-sm">
        {t("loading")}
      </div>
    );
  }

  const kpis = overview?.kpis || {};
  const hasRuns = (kpis.total_simulations || 0) > 0;

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <div className="mt-panel mt-subtle-glow p-6 relative overflow-hidden">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-[#3B82F6]/15 border border-[#3B82F6]/30 text-xs text-[#22D3EE]">
              <Sparkles className="w-3.5 h-3.5" />
              {t("dash_badge")}
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-[#F1F5F9]">
              {t("dash_title")}
            </h1>
            <p className="text-sm text-[#94A3B8]">
              {t("dash_desc")}
            </p>
            <div className="flex flex-wrap gap-3 pt-2">
              <button
                onClick={() => navigate("/scenarios")}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white text-sm font-medium transition"
              >
                <Play className="w-4 h-4" />
                {t("nav_scenarios")}
              </button>
              <button
                onClick={() => navigate("/studio")}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#15213A] hover:bg-[#1E2E4E] border border-[#24324B] text-[#F1F5F9] text-sm font-medium transition"
              >
                <Brain className="w-4 h-4 text-[#22D3EE]" />
                {t("nav_studio")}
              </button>
            </div>
          </div>
          <div className="hidden sm:flex items-center justify-center p-4 rounded-2xl bg-[#0B1224] border border-[#24324B]">
            <NeuralBrainLogo size={88} />
          </div>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {[
          { label: t("totalSimulations"), value: kpis.total_simulations ?? 0, icon: Activity, color: "text-[#22D3EE]" },
          { label: t("completedSimulations"), value: kpis.completed_simulations ?? 0, icon: CheckCircle2, color: "text-[#10B981]" },
          { label: t("registeredAgents"), value: kpis.registered_agents ?? 10, icon: Cpu, color: "text-[#8B5CF6]" },
          { label: t("availableDomains"), value: kpis.available_domains ?? 10, icon: Layers, color: "text-[#3B82F6]" },
          { label: t("avgExecutionTime"), value: `${kpis.avg_execution_ms ?? 0} ms`, icon: Clock, color: "text-[#F59E0B]" },
          { label: t("avgConfidence"), value: `${Math.round((kpis.avg_confidence ?? 0) * 100)}%`, icon: Brain, color: "text-[#C084FC]" },
        ].map((kpi) => {
          const Icon = kpi.icon;
          return (
            <div key={kpi.label} className="mt-panel p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-[#94A3B8]">{kpi.label}</span>
                <Icon className={`w-4 h-4 ${kpi.color}`} />
              </div>
              <div className="text-xl font-bold text-[#F1F5F9]">{kpi.value}</div>
            </div>
          );
        })}
      </div>

      {/* Empty State vs Real Charts */}
      {!hasRuns ? (
        <div className="mt-panel p-8 text-center space-y-4">
          <div className="w-12 h-12 rounded-full bg-[#3B82F6]/15 border border-[#3B82F6]/30 flex items-center justify-center mx-auto">
            <Brain className="w-6 h-6 text-[#22D3EE]" />
          </div>
          <h2 className="text-lg font-semibold text-[#F1F5F9]">{t("noSimulationsYet")}</h2>
          <p className="text-sm text-[#94A3B8] max-w-lg mx-auto">{t("noSimulationsDesc")}</p>
          <div className="flex items-center justify-center gap-3">
            <button
              onClick={handleRunDemoSimulation}
              disabled={runningFirst}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white text-sm font-medium disabled:opacity-50"
            >
              <Play className="w-4 h-4" />
              {runningFirst ? "Running..." : t("createFirstSim")}
            </button>
            <button
              onClick={() => navigate("/scenarios")}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-[#15213A] border border-[#24324B] text-sm text-[#F1F5F9]"
            >
              {t("dash_configure")}
            </button>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Trend Chart */}
          <div className="mt-panel p-5 lg:col-span-2">
            <h2 className="text-sm font-semibold text-[#F1F5F9] mb-4">{t("qualityTrends")}</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={overview.quality_trend}>
                  <defs>
                    <linearGradient id="utilGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#22D3EE" stopOpacity={0.35} />
                      <stop offset="95%" stopColor="#22D3EE" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="confGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#8B5CF6" stopOpacity={0.35} />
                      <stop offset="95%" stopColor="#8B5CF6" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#24324B" />
                  <XAxis dataKey="run_id" stroke="#94A3B8" fontSize={11} />
                  <YAxis domain={[0, 1]} stroke="#94A3B8" fontSize={11} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#101A30",
                      borderColor: "#24324B",
                      color: "#F1F5F9",
                      fontSize: "12px",
                    }}
                  />
                  <Area type="monotone" dataKey="utility" stroke="#22D3EE" fill="url(#utilGrad)" name="Utility" />
                  <Area type="monotone" dataKey="confidence" stroke="#8B5CF6" fill="url(#confGrad)" name="Confidence" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Recent Runs */}
          <div className="mt-panel p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("recentRuns")}</h2>
              <button
                onClick={handleRunDemoSimulation}
                disabled={runningFirst}
                className="text-xs text-[#22D3EE] hover:underline"
              >
                + Quick Run
              </button>
            </div>
            <div className="space-y-2.5">
              {overview.recent_runs.map((r: any) => (
                <button
                  key={r.id}
                  onClick={() => {
                    setActiveSimulationId(r.id);
                    navigate("/studio");
                  }}
                  className="w-full text-start p-3 rounded-lg bg-[#0B1224] hover:bg-[#15213A] border border-[#24324B] transition flex items-center justify-between gap-2"
                >
                  <div className="min-w-0">
                    <div className="text-xs font-semibold text-[#F1F5F9] truncate">
                      {r.outcome_summary?.selected_decision || r.domain_id}
                    </div>
                    <div className="text-[11px] text-[#94A3B8]">
                      {r.domain_id} • Conf {Math.round(r.confidence * 100)}%
                    </div>
                  </div>
                  <ArrowRight className="w-4 h-4 text-[#94A3B8] shrink-0" />
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Cognitive Modules Status */}
      <div className="mt-panel p-5">
        <h2 className="text-sm font-semibold text-[#F1F5F9] mb-4">{t("cognitiveModules")}</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {(overview?.cognitive_modules || []).map((mod: any) => (
            <div
              key={mod.id}
              className="p-3 rounded-lg bg-[#0B1224] border border-[#24324B] flex items-center justify-between"
            >
              <div>
                <div className="text-xs font-semibold text-[#F1F5F9]">{mod.name}</div>
                <div className="text-[11px] text-[#94A3B8]">v{mod.version}</div>
              </div>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-medium bg-[#10B981]/15 text-[#10B981] border border-[#10B981]/30">
                {mod.status}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
