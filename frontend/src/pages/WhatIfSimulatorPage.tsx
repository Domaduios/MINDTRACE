import React, { useEffect, useState } from "react";
import { GitCompare, Play } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const WhatIfSimulatorPage: React.FC = () => {
  const { activeSimulationId, notify, t } = useApp();
  const [runs, setRuns] = useState<any[]>([]);
  const [baseId, setBaseId] = useState(activeSimulationId || "");
  const [budget, setBudget] = useState(0.55);
  const [maxRisk, setMaxRisk] = useState(0.45);
  const [affectiveEnabled, setAffectiveEnabled] = useState(false);
  const [attentionCap, setAttentionCap] = useState(3);
  const [comparison, setComparison] = useState<any>(null);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    api.getSimulations(25).then((list) => {
      setRuns(list);
      if (!baseId && list[0]) setBaseId(list[0].id);
    });
  }, []);

  const handleRunWhatIf = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!baseId) {
      notify("error", "Select a base simulation first.");
      return;
    }
    setRunning(true);
    try {
      const res = await api.runWhatIf({
        base_simulation_id: baseId,
        parameter_overrides: {
          affective_enabled: affectiveEnabled,
          attention_capacity: Number(attentionCap),
        },
        constraint_overrides: {
          budget: Number(budget),
          max_risk: Number(maxRisk),
        },
      });
      setComparison(res);
      notify("success", "What-if simulation completed");
    } catch (err: any) {
      notify("error", err.message);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
          <GitCompare className="w-5 h-5 text-[#C084FC]" />
          {t("wi_title")}
        </h1>
        <p className="text-xs text-[#94A3B8] mt-1">{t("wi_subtitle")}</p>
      </div>

      <form onSubmit={handleRunWhatIf} className="mt-panel p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-4 items-end">
        <div className="lg:col-span-2">
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("wi_baseRun")}</label>
          <select
            value={baseId}
            onChange={(e) => setBaseId(e.target.value)}
            className="mt-input"
          >
            {runs.map((r) => (
              <option key={r.id} value={r.id}>
                {r.domain_id} • {r.outcome_summary?.selected_decision || r.id.slice(0, 8)}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("wi_modBudget")}</label>
          <input
            type="number"
            step="0.05"
            min="0.1"
            max="5"
            value={budget}
            onChange={(e) => setBudget(parseFloat(e.target.value))}
            className="mt-input"
          />
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("sc_maxRisk")}</label>
          <input
            type="number"
            step="0.05"
            min="0.1"
            max="1"
            value={maxRisk}
            onChange={(e) => setMaxRisk(parseFloat(e.target.value))}
            className="mt-input"
          />
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("sc_attentionCap")}</label>
          <input
            type="number"
            min="1"
            max="10"
            value={attentionCap}
            onChange={(e) => setAttentionCap(parseInt(e.target.value, 10))}
            className="mt-input"
          />
        </div>
        <div className="flex items-center justify-between gap-2">
          <label className="inline-flex items-center gap-1.5 text-xs cursor-pointer">
            <input
              type="checkbox"
              checked={affectiveEnabled}
              onChange={(e) => setAffectiveEnabled(e.target.checked)}
              className="accent-[#22D3EE]"
            />
            {t("wi_affectOn")}
          </label>
          <button type="submit" disabled={running || !baseId} className="mt-btn-primary">
            <Play className="w-3.5 h-3.5" /> {running ? t("running") : t("wi_compareBtn")}
          </button>
        </div>
      </form>

      {comparison ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="mt-panel p-5 space-y-2.5 text-xs">
            <div className="text-[#94A3B8] font-semibold uppercase text-[11px]">{t("wi_original")}</div>
            <div className="text-base font-bold text-[#F1F5F9]">
              {comparison.base_run.outcome_summary?.selected_decision}
            </div>
            <div className="tabular-nums">Utility: {comparison.base_run.outcome_summary?.expected_utility}</div>
            <div className="tabular-nums">Confidence: {(comparison.base_run.confidence * 100).toFixed(1)}%</div>
          </div>

          <div className="mt-panel-elevated p-5 space-y-2.5 text-xs border-[#22D3EE]/50">
            <div className="text-[#22D3EE] font-semibold uppercase text-[11px]">{t("wi_modified")}</div>
            <div className="text-base font-bold text-[#F1F5F9]">
              {comparison.what_if_run.outcome_summary?.selected_decision}
            </div>
            <div className="tabular-nums">Utility: {comparison.what_if_run.outcome_summary?.expected_utility}</div>
            <div className="tabular-nums">Confidence: {(comparison.what_if_run.confidence * 100).toFixed(1)}%</div>
          </div>

          <div className="mt-panel p-5 space-y-2.5 text-xs">
            <div className="text-[#C084FC] font-semibold uppercase text-[11px] flex items-center gap-1.5">
              <GitCompare className="w-4 h-4" /> {t("wi_deltaTitle")}
            </div>
            <div className="tabular-nums">Utility Delta: {comparison.diff.utility_delta}</div>
            <div className="tabular-nums">Confidence Delta: {comparison.diff.confidence_delta}</div>
            <div className={comparison.diff.decision_changed ? "text-[#10B981] font-semibold" : "text-[#94A3B8]"}>
              {t("wi_decisionChanged")}: {comparison.diff.decision_changed ? t("wi_yes") : t("wi_no")}
            </div>
          </div>
        </div>
      ) : (
        <div className="mt-panel p-10 text-center text-xs text-[#94A3B8]">
          <GitCompare className="w-8 h-8 text-[#C084FC] mx-auto mb-2" />
          {t("wi_empty")}
        </div>
      )}
    </div>
  );
};
