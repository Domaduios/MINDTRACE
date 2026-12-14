import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  Brain,
  CheckCircle2,
  Clock,
  Cpu,
  FlaskConical,
  Layers,
  Network,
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
  const { t, setActiveSimulationId, notify, language } = useApp();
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
      <div className="space-y-6">
        <div className="mt-panel p-8 h-44 animate-pulse bg-[#101A30]/50" />
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="mt-panel p-4 h-24 animate-pulse bg-[#101A30]/50" />
          ))}
        </div>
        <div className="text-center text-xs text-[#94A3B8]">{t("loading")}</div>
      </div>
    );
  }

  const kpis = overview?.kpis || {};
  const hasRuns = (kpis.total_simulations || 0) > 0;

  return (
    <div className="space-y-6">
      {/* Hero Command Banner */}
      <section className="mt-panel mt-subtle-glow mt-grid-bg p-6 lg:p-8 relative overflow-hidden">
        <div className="absolute -top-24 -end-24 w-72 h-72 rounded-full bg-[#3B82F6]/10 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 start-1/3 w-64 h-64 rounded-full bg-[#22D3EE]/10 blur-3xl pointer-events-none" />

        <div className="relative flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
          <div className="space-y-3 max-w-3xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#3B82F6]/15 border border-[#3B82F6]/30 text-xs font-medium text-[#22D3EE]">
              <Sparkles className="w-3.5 h-3.5" />
              {t("dash_badge")}
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#F1F5F9] leading-tight">
              {t("dash_title")}
            </h1>
            <p className="text-sm text-[#94A3B8] leading-relaxed max-w-2xl">
              {t("dash_desc")}
            </p>
            <div className="flex flex-wrap items-center gap-3 pt-2">
              <button onClick={() => navigate("/scenarios")} className="mt-btn-primary">
                <Play className="w-4 h-4" />
                {t("nav_scenarios")}
              </button>
              <button onClick={() => navigate("/studio")} className="mt-btn-secondary">
                <Brain className="w-4 h-4 text-[#22D3EE]" />
                {t("nav_studio")}
              </button>
              <button onClick={() => navigate("/agents")} className="mt-btn-secondary">
                <Network className="w-4 h-4 text-[#8B5CF6]" />
                {t("nav_agents")}
              </button>
              <button onClick={() => navigate("/experiments")} className="mt-btn-secondary">
                <FlaskConical className="w-4 h-4 text-[#10B981]" />
                {t("nav_experiments")}
              </button>
            </div>
          </div>

          <div className="hidden sm:flex flex-col items-center justify-center p-5 rounded-2xl bg-[#070B18]/80 border border-[#24324B] shadow-2xl shrink-0">
            <NeuralBrainLogo size={92} />
            <div className="mt-2 text-[10px] font-semibold tracking-widest text-[#22D3EE] uppercase">
              {language === "ar" ? "النواة المعرفية النشطة" : "Cognitive Core Active"}
            </div>
          </div>
        </div>
      </section>

      {/* KPI Metrics Grid */}
      <section className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {[
          {
            label: t("totalSimulations"),
            value: kpis.total_simulations ?? 0,
            icon: Activity,
            color: "text-[#22D3EE]",
            accent: "border-t-[#22D3EE]/60",
          },
          {
            label: t("completedSimulations"),
            value: kpis.completed_simulations ?? 0,
            icon: CheckCircle2,
            color: "text-[#10B981]",
            accent: "border-t-[#10B981]/60",
          },
          {
            label: t("registeredAgents"),
            value: kpis.registered_agents ?? 10,
            icon: Cpu,
            color: "text-[#8B5CF6]",
            accent: "border-t-[#8B5CF6]/60",
          },
          {
            label: t("availableDomains"),
            value: kpis.available_domains ?? 10,
            icon: Layers,
            color: "text-[#3B82F6]",
            accent: "border-t-[#3B82F6]/60",
          },
          {
            label: t("avgExecutionTime"),
            value: `${kpis.avg_execution_ms ?? 0} ms`,
            icon: Clock,
            color: "text-[#F59E0B]",
            accent: "border-t-[#F59E0B]/60",
          },
          {
            label: t("avgConfidence"),
            value: `${Math.round((kpis.avg_confidence ?? 0) * 100)}%`,
            icon: Brain,
            color: "text-[#C084FC]",
            accent: "border-t-[#C084FC]/60",
          },
        ].map((kpi) => {
          const Icon = kpi.icon;
          return (
            <div key={kpi.label} className={`mt-panel border-t-2 ${kpi.accent} p-4 flex flex-col justify-between`}>
              <div className="flex items-center justify-between gap-2 mb-2">
                <span className="text-[11px] font-medium text-[#94A3B8] truncate">{kpi.label}</span>
                <div className="p-1.5 rounded-lg bg-[#070B18] border border-[#24324B]">
                  <Icon className={`w-3.5 h-3.5 ${kpi.color}`} />
                </div>
              </div>
              <div className="text-xl font-bold text-[#F1F5F9] tabular-nums">{kpi.value}</div>
            </div>
          );
        })}
      </section>

      {/* Empty State vs Live Telemetry */}
      {!hasRuns ? (
        <section className="mt-panel p-10 text-center space-y-4">
          <div className="w-14 h-14 rounded-2xl bg-[#3B82F6]/15 border border-[#3B82F6]/30 flex items-center justify-center mx-auto">
            <Brain className="w-7 h-7 text-[#22D3EE]" />
          </div>
          <h2 className="text-lg font-semibold text-[#F1F5F9]">{t("noSimulationsYet")}</h2>
          <p className="text-sm text-[#94A3B8] max-w-lg mx-auto">{t("noSimulationsDesc")}</p>
          <div className="flex flex-wrap items-center justify-center gap-3 pt-1">
            <button onClick={handleRunDemoSimulation} disabled={runningFirst} className="mt-btn-primary">
              <Play className="w-4 h-4" />
              {runningFirst ? t("running") : t("createFirstSim")}
            </button>
            <button onClick={() => navigate("/scenarios")} className="mt-btn-secondary">
              {t("dash_configure")}
            </button>
          </div>
        </section>
      ) : (
        <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Trend Chart */}
          <div className="mt-panel p-5 lg:col-span-2 flex flex-col">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("qualityTrends")}</h2>
                <p className="text-[11px] text-[#94A3B8]">
                  {language === "ar"
                    ? "تطور المنفعة المتوقعة ومستوى الثقة عبر التشغيلات"
                    : "Expected utility & calibrated confidence trajectory across runs"}
                </p>
              </div>
              <div className="flex items-center gap-3 text-[11px]">
                <span className="flex items-center gap-1.5 text-[#22D3EE]">
                  <span className="w-2 h-2 rounded-full bg-[#22D3EE]" /> Utility
                </span>
                <span className="flex items-center gap-1.5 text-[#8B5CF6]">
                  <span className="w-2 h-2 rounded-full bg-[#8B5CF6]" /> Confidence
                </span>
              </div>
            </div>
            <div className="h-64 w-full">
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
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                  <XAxis dataKey="run_id" stroke="#94A3B8" fontSize={11} />
                  <YAxis domain={[0, 1]} stroke="#94A3B8" fontSize={11} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#0B1224",
                      borderColor: "#24324B",
                      borderRadius: "10px",
                      color: "#F1F5F9",
                      fontSize: "12px",
                    }}
                  />
                  <Area type="monotone" dataKey="utility" stroke="#22D3EE" strokeWidth={2} fill="url(#utilGrad)" name="Utility" />
                  <Area type="monotone" dataKey="confidence" stroke="#8B5CF6" strokeWidth={2} fill="url(#confGrad)" name="Confidence" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Recent Runs */}
          <div className="mt-panel p-5 flex flex-col">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("recentRuns")}</h2>
              <button
                onClick={handleRunDemoSimulation}
                disabled={runningFirst}
                className="text-xs font-medium text-[#22D3EE] hover:text-[#67E8F9] transition-colors disabled:opacity-50"
              >
                {runningFirst ? t("running") : "+ Quick Run"}
              </button>
            </div>
            <div className="space-y-2.5 overflow-y-auto max-h-64 pe-1">
              {overview.recent_runs.map((r: any) => (
                <button
                  key={r.id}
                  onClick={() => {
                    setActiveSimulationId(r.id);
                    navigate("/studio");
                  }}
                  className="w-full text-start p-3 rounded-xl bg-[#070B18]/80 hover:bg-[#15213A] border border-[#24324B] hover:border-[#3B82F6]/40 transition-all flex items-center justify-between gap-2 group"
                >
                  <div className="min-w-0 space-y-1">
                    <div className="text-xs font-semibold text-[#F1F5F9] truncate group-hover:text-[#22D3EE] transition-colors">
                      {r.outcome_summary?.selected_decision || r.domain_id}
                    </div>
                    <div className="flex items-center gap-2 text-[11px] text-[#94A3B8]">
                      <span className="px-1.5 py-0.5 rounded bg-[#101A30] border border-[#24324B] text-[10px]">
                        {r.domain_id}
                      </span>
                      <span className="tabular-nums">Conf {Math.round(r.confidence * 100)}%</span>
                    </div>
                  </div>
                  <ArrowRight className="w-4 h-4 text-[#64748B] group-hover:text-[#22D3EE] shrink-0 transition-colors" />
                </button>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Cognitive Modules Status Matrix */}
      <section className="mt-panel p-5">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("cognitiveModules")}</h2>
            <p className="text-[11px] text-[#94A3B8]">
              {language === "ar"
                ? "حالة الوحدات المعرفية التسع المترابطة في النواة"
                : "Operational status of all 9 interconnected computational cognitive modules"}
            </p>
          </div>
          <button onClick={() => navigate("/models")} className="text-xs text-[#22D3EE] hover:underline">
            {t("nav_models")} →
          </button>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {(overview?.cognitive_modules || []).map((mod: any) => (
            <div
              key={mod.id}
              className="p-3.5 rounded-xl bg-[#070B18]/70 border border-[#24324B] hover:border-[#3B82F6]/40 transition-colors flex items-center justify-between"
            >
              <div className="flex items-center gap-3 min-w-0">
                <div className="w-8 h-8 rounded-lg bg-[#101A30] border border-[#24324B] flex items-center justify-center shrink-0">
                  <Brain className="w-4 h-4 text-[#22D3EE]" />
                </div>
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-[#F1F5F9] truncate">{mod.name}</div>
                  <div className="text-[11px] text-[#94A3B8]">v{mod.version}</div>
                </div>
              </div>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-[#10B981]/15 text-[#10B981] border border-[#10B981]/30 shrink-0">
                {mod.status}
              </span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
