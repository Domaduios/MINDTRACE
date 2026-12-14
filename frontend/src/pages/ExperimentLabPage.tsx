import React, { useEffect, useState } from "react";
import { FlaskConical, Play } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const ExperimentLabPage: React.FC = () => {
  const { notify, t } = useApp();
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [presets, setPresets] = useState<Record<string, any[]>>({});
  const [experiments, setExperiments] = useState<any[]>([]);
  const [name, setName] = useState("Ablation Study: Baseline vs Cognitive Core");
  const [scenarioId, setScenarioId] = useState("");
  const [ablationType, setAblationType] = useState("baseline_vs_core");
  const [repetitions, setRepetitions] = useState(3);
  const [running, setRunning] = useState(false);

  const load = async () => {
    try {
      const [sc, pr, ex] = await Promise.all([
        api.getScenarios(),
        api.getExperimentPresets(),
        api.getExperiments(),
      ]);
      setScenarios(sc);
      setPresets(pr);
      setExperiments(ex);
      if (!scenarioId && sc[0]) setScenarioId(sc[0].id);
    } catch (err: any) {
      notify("error", err.message);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleRun = async (e: React.FormEvent) => {
    e.preventDefault();
    const sc = scenarios.find((s) => s.id === scenarioId);
    if (!sc) return;
    setRunning(true);
    try {
      await api.createAndRunExperiment({
        name,
        domain_id: sc.domain_id,
        scenario_id: sc.id,
        ablation_type: ablationType,
        repetitions: Number(repetitions),
        base_seed: 42,
      });
      notify("success", "Controlled ablation experiment completed");
      await load();
    } catch (err: any) {
      notify("error", err.message);
    } finally {
      setRunning(false);
    }
  };

  const latestVariants = experiments[0]?.runs?.[0]?.results_summary?.variants || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
          <FlaskConical className="w-5 h-5 text-[#10B981]" />
          {t("exp_title")}
        </h1>
        <p className="text-xs text-[#94A3B8] mt-1">{t("exp_subtitle")}</p>
      </div>

      <form onSubmit={handleRun} className="mt-panel p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 items-end">
        <div className="lg:col-span-2">
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("exp_name")}</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="mt-input"
          />
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("exp_scenario")}</label>
          <select
            value={scenarioId}
            onChange={(e) => setScenarioId(e.target.value)}
            className="mt-input"
          >
            {scenarios.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("exp_preset")}</label>
          <select
            value={ablationType}
            onChange={(e) => setAblationType(e.target.value)}
            className="mt-input"
          >
            {Object.keys(presets).map((k) => (
              <option key={k} value={k}>
                {k}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <input
            type="number"
            min="1"
            max="10"
            value={repetitions}
            onChange={(e) => setRepetitions(parseInt(e.target.value, 10))}
            className="mt-input w-16"
            title="Repetitions"
          />
          <button
            type="submit"
            disabled={running}
            className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl bg-gradient-to-r from-[#8B5CF6] to-[#7C3AED] hover:from-[#A78BFA] hover:to-[#8B5CF6] text-white text-xs font-semibold shadow-lg shadow-violet-500/20"
          >
            <Play className="w-3.5 h-3.5" /> {running ? t("running") : t("exp_runStudy")}
          </button>
        </div>
      </form>

      {latestVariants.length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="mt-panel p-5">
            <h2 className="text-sm font-semibold mb-4">{t("exp_chartTitle")}</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={latestVariants}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                  <XAxis dataKey="variant_name" stroke="#94A3B8" fontSize={10} />
                  <YAxis domain={[0, 1]} stroke="#94A3B8" fontSize={11} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#0B1224",
                      borderColor: "#24324B",
                      borderRadius: "10px",
                      fontSize: 12,
                    }}
                  />
                  <Legend />
                  <Bar dataKey="mean_utility" name="Mean Utility" fill="#22D3EE" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="mean_confidence" name="Mean Confidence" fill="#8B5CF6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="mt-panel p-5 space-y-3">
            <h2 className="text-sm font-semibold">{t("exp_metricsTitle")}</h2>
            {latestVariants.map((v: any) => (
              <div key={v.variant_name} className="p-3.5 rounded-xl bg-[#070B18]/80 border border-[#24324B] text-xs space-y-1">
                <div className="font-semibold text-[#F1F5F9]">{v.variant_name}</div>
                <div className="text-[#94A3B8] tabular-nums">
                  Mean Utility: <strong className="text-[#22D3EE]">{v.mean_utility}</strong> (±{v.std_utility}) •
                  Mean Conf: <strong className="text-[#10B981]">{v.mean_confidence}</strong> •
                  Avg Latency: {v.mean_duration_ms} ms
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="mt-panel p-10 text-center text-xs text-[#94A3B8]">
          <FlaskConical className="w-8 h-8 text-[#8B5CF6] mx-auto mb-2" />
          {t("exp_empty")}
        </div>
      )}
    </div>
  );
};
