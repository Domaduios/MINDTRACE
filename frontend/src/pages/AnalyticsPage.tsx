import React, { useEffect, useState } from "react";
import { BarChart3 } from "lucide-react";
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

export const AnalyticsPage: React.FC = () => {
  const { notify, t } = useApp();
  const [agentMetrics, setAgentMetrics] = useState<any[]>([]);
  const [domainMetrics, setDomainMetrics] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([api.getAgentMetrics(), api.getDomainMetrics()])
      .then(([ag, dom]) => {
        setAgentMetrics(ag);
        setDomainMetrics(dom);
      })
      .catch((err) => notify("error", err.message));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-[#F1F5F9]">{t("ana_title")}</h1>
        <p className="text-xs text-[#94A3B8]">
          {t("ana_subtitle")}
        </p>
      </div>

      {agentMetrics.length === 0 && domainMetrics.length === 0 ? (
        <div className="mt-panel p-8 text-center text-xs text-[#94A3B8]">
          <BarChart3 className="w-7 h-7 text-[#22D3EE] mx-auto mb-2" />
          {t("ana_empty")}
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="mt-panel p-5">
            <h2 className="text-sm font-semibold mb-4">{t("ana_agentLatency")}</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={agentMetrics}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#24324B" />
                  <XAxis dataKey="agent_id" stroke="#94A3B8" fontSize={10} />
                  <YAxis stroke="#94A3B8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: "#101A30", borderColor: "#24324B", fontSize: 12 }} />
                  <Bar dataKey="avg_duration_ms" name="Avg Duration (ms)" fill="#22D3EE" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="mt-panel p-5">
            <h2 className="text-sm font-semibold mb-4">{t("ana_domainUtility")}</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={domainMetrics}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#24324B" />
                  <XAxis dataKey="domain_id" stroke="#94A3B8" fontSize={10} />
                  <YAxis domain={[0, 1]} stroke="#94A3B8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: "#101A30", borderColor: "#24324B", fontSize: 12 }} />
                  <Legend />
                  <Bar dataKey="avg_decision_utility" name="Avg Utility" fill="#3B82F6" />
                  <Bar dataKey="avg_calibrated_confidence" name="Avg Confidence" fill="#8B5CF6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
