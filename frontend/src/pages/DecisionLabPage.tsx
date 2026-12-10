import React, { useEffect, useState } from "react";
import { Scale } from "lucide-react";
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

export const DecisionLabPage: React.FC = () => {
  const { activeSimulationId, notify, t } = useApp();
  const [decisions, setDecisions] = useState<any[]>([]);
  const [selectedIdx, setSelectedIdx] = useState(0);

  useEffect(() => {
    api
      .getDecisions(activeSimulationId || undefined)
      .then(setDecisions)
      .catch((err) => notify("error", err.message));
  }, [activeSimulationId]);

  const active = decisions[selectedIdx];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-[#F1F5F9]">{t("dec_title")}</h1>
          <p className="text-xs text-[#94A3B8]">
            {t("dec_subtitle")}
          </p>
        </div>
        {decisions.length > 1 && (
          <select
            value={selectedIdx}
            onChange={(e) => setSelectedIdx(Number(e.target.value))}
            className="bg-[#101A30] border border-[#24324B] rounded-lg px-3 py-1.5 text-xs"
          >
            {decisions.map((d, idx) => (
              <option key={d.id} value={idx}>
                {d.selected_name} ({d.simulation_id.slice(0, 8)})
              </option>
            ))}
          </select>
        )}
      </div>

      {!active ? (
        <div className="mt-panel p-8 text-center text-xs text-[#94A3B8]">
          <Scale className="w-7 h-7 text-[#3B82F6] mx-auto mb-2" />
          {t("dec_empty")}
        </div>
      ) : (
        <>
          <div className="mt-panel p-5 space-y-2">
            <div className="text-xs text-[#22D3EE] font-semibold uppercase">{t("dec_recommended")}</div>
            <div className="text-lg font-bold text-[#F1F5F9]">{active.selected_name}</div>
            <p className="text-xs text-[#94A3B8]">{active.rationale}</p>
            <div className="flex flex-wrap gap-2 pt-2">
              {Object.entries(active.criteria_weights || {}).map(([k, v]) => (
                <span
                  key={k}
                  className="px-2.5 py-1 rounded bg-[#0B1224] border border-[#24324B] text-[11px]"
                >
                  {k}: <strong className="text-[#22D3EE]">{String(v)}</strong>
                </span>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="mt-panel p-5">
              <h2 className="text-sm font-semibold mb-4">{t("dec_chartTitle")}</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={active.alternatives}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#24324B" />
                    <XAxis dataKey="name" stroke="#94A3B8" fontSize={10} />
                    <YAxis domain={[0, 1]} stroke="#94A3B8" fontSize={11} />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#101A30", borderColor: "#24324B", fontSize: 12 }}
                    />
                    <Legend />
                    <Bar dataKey="utility_score" name="Expected Utility" fill="#22D3EE" />
                    <Bar dataKey="risk_score" name="Risk" fill="#F59E0B" />
                    <Bar dataKey="regret_score" name="Regret" fill="#8B5CF6" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="mt-panel p-5 space-y-3">
              <h2 className="text-sm font-semibold">{t("dec_matrixTitle")}</h2>
              <div className="space-y-2">
                {active.alternatives.map((alt: any) => (
                  <div
                    key={alt.id}
                    className={`p-3 rounded-lg border text-xs ${
                      alt.is_selected
                        ? "bg-[#3B82F6]/10 border-[#22D3EE]"
                        : "bg-[#0B1224] border-[#24324B]"
                    }`}
                  >
                    <div className="flex items-center justify-between font-semibold">
                      <span>{alt.name}</span>
                      <span className="text-[#22D3EE]">U = {alt.utility_score}</span>
                    </div>
                    <div className="text-[11px] text-[#94A3B8] mt-1">
                      Risk: {alt.risk_score} • Regret: {alt.regret_score} • Constraints:{" "}
                      {alt.constraints_satisfied ? "Satisfied" : "Violated"}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
