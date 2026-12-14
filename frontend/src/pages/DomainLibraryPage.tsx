import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { BookOpen, Play, ShieldAlert } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const DomainLibraryPage: React.FC = () => {
  const { setActiveSimulationId, notify, searchQuery, t } = useApp();
  const navigate = useNavigate();
  const [domains, setDomains] = useState<any[]>([]);

  useEffect(() => {
    api.getDomains().then(setDomains).catch((err) => notify("error", err.message));
  }, []);

  const filtered = domains.filter(
    (d) =>
      !searchQuery ||
      d.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.description.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const handleRunTemplate = async (domainId: string, tpl: any) => {
    try {
      const sc = await api.createScenario({
        domain_id: domainId,
        template_id: tpl.id,
        name: tpl.name,
        description: tpl.description,
        observations: tpl.payload.observations || [],
        goals: tpl.payload.goals || [],
        constraints: tpl.payload.constraints || {},
        parameters: tpl.payload.parameters || {},
      });
      const run = await api.runSimulation({ scenario_id: sc.id, random_seed: 42 });
      setActiveSimulationId(run.id);
      notify("success", `Executed ${tpl.name}`);
      navigate("/studio");
    } catch (err: any) {
      notify("error", err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
          <BookOpen className="w-5 h-5 text-[#3B82F6]" />
          {t("dom_title")}
        </h1>
        <p className="text-xs text-[#94A3B8] mt-1">{t("dom_subtitle")}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {filtered.map((d) => (
          <div key={d.id} className="mt-panel p-5 flex flex-col justify-between gap-4">
            <div className="space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="text-[10px] uppercase tracking-wider font-semibold text-[#22D3EE]">
                    {d.category}
                  </div>
                  <h2 className="text-base font-bold text-[#F1F5F9] flex items-center gap-2 mt-0.5">
                    <BookOpen className="w-4 h-4 text-[#3B82F6]" /> {d.name}
                  </h2>
                </div>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-[#10B981]/15 text-[#10B981] border border-[#10B981]/30">
                  {d.status}
                </span>
              </div>

              <p className="text-xs text-[#94A3B8] leading-relaxed">{d.description}</p>

              {d.safety_notice && (
                <div className="p-3 rounded-xl bg-[#F59E0B]/10 border border-[#F59E0B]/30 text-[11px] text-[#F59E0B] flex items-start gap-2">
                  <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5" />
                  <span>{d.safety_notice}</span>
                </div>
              )}

              <div className="flex flex-wrap gap-1.5">
                {(d.evaluation_metrics || []).map((m: string) => (
                  <span
                    key={m}
                    className="px-2 py-0.5 rounded-md bg-[#070B18] border border-[#24324B] text-[10px] text-[#94A3B8]"
                  >
                    {m}
                  </span>
                ))}
              </div>
            </div>

            {d.templates?.length > 0 && (
              <div className="pt-3 border-t border-[#24324B] flex flex-wrap gap-2">
                {d.templates.map((tpl: any) => (
                  <button
                    key={tpl.id}
                    onClick={() => handleRunTemplate(d.id, tpl)}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-[#3B82F6]/15 hover:bg-[#3B82F6]/25 border border-[#3B82F6]/40 text-xs font-medium text-[#22D3EE] transition-colors"
                  >
                    <Play className="w-3 h-3" /> {t("dom_runTemplate")}: {tpl.name}
                  </button>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
