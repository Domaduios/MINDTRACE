import React, { useEffect, useState } from "react";
import { Download, FileText } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const ReportsPage: React.FC = () => {
  const { activeSimulationId, notify, t } = useApp();
  const [reports, setReports] = useState<any[]>([]);
  const [runs, setRuns] = useState<any[]>([]);
  const [reportType, setReportType] = useState("cognitive_trace");
  const [format, setFormat] = useState("csv");
  const [simId, setSimId] = useState(activeSimulationId || "");
  const [title, setTitle] = useState("MINDTRACE Simulation Audit Report");

  const load = async () => {
    const [reps, simList] = await Promise.all([api.getReports(), api.getSimulations(25)]);
    setReports(reps);
    setRuns(simList);
    if (!simId && simList[0]) setSimId(simList[0].id);
  };

  useEffect(() => {
    load().catch((err) => notify("error", err.message));
  }, []);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.generateReport({
        report_type: reportType,
        title,
        format,
        simulation_id: simId || undefined,
      });
      notify("success", "Report generated");
      await load();
    } catch (err: any) {
      notify("error", err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-[#F1F5F9]">{t("rep_title")}</h1>
        <p className="text-xs text-[#94A3B8]">
          {t("rep_subtitle")}
        </p>
      </div>

      <form onSubmit={handleGenerate} className="mt-panel p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 items-end">
        <div className="lg:col-span-2">
          <label className="block text-xs text-[#94A3B8] mb-1">{t("rep_docTitle")}</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-2 text-xs"
          />
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1">{t("rep_type")}</label>
          <select
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
            className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-2 text-xs"
          >
            <option value="cognitive_trace">{t("rep_optTrace")}</option>
            <option value="simulation">{t("rep_optSim")}</option>
            <option value="decision_comparison">{t("rep_optDec")}</option>
            <option value="agent_collaboration">{t("rep_optAgents")}</option>
          </select>
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1">{t("rep_simRun")}</label>
          <select
            value={simId}
            onChange={(e) => setSimId(e.target.value)}
            className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-2 text-xs"
          >
            <option value="">{t("rep_allRuns")}</option>
            {runs.map((r) => (
              <option key={r.id} value={r.id}>
                {r.domain_id} • {r.id.slice(0, 8)}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={format}
            onChange={(e) => setFormat(e.target.value)}
            className="bg-[#0B1224] border border-[#24324B] rounded-lg px-2.5 py-2 text-xs"
          >
            <option value="csv">CSV</option>
            <option value="json">JSON</option>
          </select>
          <button
            type="submit"
            className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg bg-[#3B82F6] text-white text-xs font-medium"
          >
            <FileText className="w-3.5 h-3.5" /> {t("rep_generate")}
          </button>
        </div>
      </form>

      <div className="mt-panel p-5 space-y-3">
        <h2 className="text-sm font-semibold">{t("rep_exports")} ({reports.length})</h2>
        {reports.length === 0 ? (
          <div className="text-xs text-[#94A3B8] py-4">{t("rep_empty")}</div>
        ) : (
          <div className="space-y-2">
            {reports.map((rep) => (
              <div
                key={rep.id}
                className="p-3 rounded-lg bg-[#0B1224] border border-[#24324B] flex items-center justify-between text-xs"
              >
                <div>
                  <div className="font-semibold text-[#F1F5F9]">{rep.title}</div>
                  <div className="text-[11px] text-[#94A3B8]">
                    {rep.report_type} • {rep.format.toUpperCase()} • {new Date(rep.created_at).toLocaleString()}
                  </div>
                </div>
                <a
                  href={api.reportDownloadUrl(rep.id)}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#15213A] border border-[#24324B] text-[#22D3EE] hover:bg-[#1E2E4E]"
                >
                  <Download className="w-3.5 h-3.5" /> {t("rep_download")}
                </a>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
