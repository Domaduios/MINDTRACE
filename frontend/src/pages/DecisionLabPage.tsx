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
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
            <Scale className="w-5 h-5 text-[#22D3EE]" />
            {t("dec_title")}
          </h1>
          <p className="text-xs text-[#94A3B8] mt-1">{t("dec_subtitle")}</p>
        </div>
        {decisions.length > 1 && (
          <select
            value={selectedIdx}
            onChange={(e) => setSelectedIdx(Number(e.target.value))}
            className="mt-input w-auto min-w-[240px]"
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
        <div className="mt-panel p-10 text-center text-xs text-[#94A3B8]">
          <Scale className="w-8 h-8 text-[#3B82F6] mx-auto mb-2" />
          {t("dec_empty")}
        </div>
      ) : (
        <>
          <div className="mt-panel-elevated p-6 space-y-3 border-[#22D3EE]/30">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-[11px] text-[#22D3EE] font-semibold uppercase tracking-wider">
                {t("dec_recommended")}
              </span>
              <span className="text-xs font-mono text-[#10B981] px-2.5 py-0.5 rounded-full bg-[#10B981]/10 border border-[#10B981]/30">
                Expected Utility: {active.expected_utility}
              </span>
            </div>
            <div className="text-xl font-bold text-[#F1F5F9]">{active.selected_name}</div>
            <p className="text-xs text-[#94A3B8] leading-relaxed">{active.rationale}</p>
            <div className="flex flex-wrap gap-2 pt-2">
              {Object.entries(active.criteria_weights || {}).map(([k, v]) => (
                <span
                  key={k}
                  className="px-3 py-1 rounded-lg bg-[#070B18] border border-[#24324B] text-[11px]"
                >
                  {k}: <strong className="text-[#22D3EE] tabular-nums">{String(v)}</strong>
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
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis dataKey="name" stroke="#94A3B8" fontSize={10} />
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
                    <Bar dataKey="utility_score" name="Expected Utility" fill="#22D3EE" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="risk_score" name="Risk" fill="#F59E0B" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="regret_score" name="Regret" fill="#8B5CF6" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="mt-panel p-5 space-y-3">
              <h2 className="text-sm font-semibold">{t("dec_matrixTitle")}</h2>
              <div className="space-y-2.5">
                {active.alternatives.map((alt: any) => (
                  <div
                    key={alt.id}
                    className={`p-3.5 rounded-xl border text-xs transition-colors ${
                      alt.is_selected
                        ? "bg-[#3B82F6]/10 border-[#22D3EE]"
                        : "bg-[#070B18]/80 border-[#24324B]"
                    }`}
                  >
                    <div className="flex items-center justify-between font-semibold">
                      <span className="text-[#F1F5F9]">{alt.name}</span>
                      <span className="text-[#22D3EE] tabular-nums">U = {alt.utility_score}</span>
                    </div>
                    <div className="text-[11px] text-[#94A3B8] mt-1 tabular-nums">
                      Risk: {alt.risk_score} • Regret: {alt.regret_score} • Constraints:{" "}
                      <span className={alt.constraints_satisfied ? "text-[#10B981]" : "text-[#EF4444]"}>
                        {alt.constraints_satisfied ? "Satisfied" : "Violated"}
                      </span>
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
