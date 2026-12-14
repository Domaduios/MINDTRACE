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
        <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
          <FileText className="w-5 h-5 text-[#22D3EE]" />
          {t("rep_title")}
        </h1>
        <p className="text-xs text-[#94A3B8] mt-1">{t("rep_subtitle")}</p>
      </div>

      <form onSubmit={handleGenerate} className="mt-panel p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 items-end">
        <div className="lg:col-span-2">
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("rep_docTitle")}</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="mt-input"
          />
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("rep_type")}</label>
          <select
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
            className="mt-input"
          >
            <option value="cognitive_trace">{t("rep_optTrace")}</option>
            <option value="simulation">{t("rep_optSim")}</option>
            <option value="decision_comparison">{t("rep_optDec")}</option>
            <option value="agent_collaboration">{t("rep_optAgents")}</option>
          </select>
        </div>
        <div>
          <label className="block text-xs text-[#94A3B8] mb-1.5">{t("rep_simRun")}</label>
          <select
            value={simId}
            onChange={(e) => setSimId(e.target.value)}
            className="mt-input"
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
            className="mt-input w-24"
          >
            <option value="csv">CSV</option>
            <option value="json">JSON</option>
          </select>
          <button type="submit" className="flex-1 mt-btn-primary">
            <FileText className="w-3.5 h-3.5" /> {t("rep_generate")}
          </button>
        </div>
      </form>

      <div className="mt-panel p-5 space-y-3">
        <h2 className="text-sm font-semibold">
          {t("rep_exports")} ({reports.length})
        </h2>
        {reports.length === 0 ? (
          <div className="text-xs text-[#94A3B8] py-8 text-center">{t("rep_empty")}</div>
        ) : (
          <div className="space-y-2.5">
            {reports.map((rep) => (
              <div
                key={rep.id}
                className="p-3.5 rounded-xl bg-[#070B18]/80 border border-[#24324B] flex items-center justify-between gap-3 text-xs"
              >
                <div>
                  <div className="font-semibold text-[#F1F5F9]">{rep.title}</div>
                  <div className="text-[11px] text-[#94A3B8] mt-0.5">
                    {rep.report_type} • {rep.format.toUpperCase()} • {new Date(rep.created_at).toLocaleString()}
                  </div>
                </div>
                <a
                  href={api.reportDownloadUrl(rep.id)}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-btn-secondary text-[#22D3EE]"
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
