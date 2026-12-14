import React, { useEffect, useState } from "react";
import { Cpu } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const ModelRegistryPage: React.FC = () => {
  const { notify, t } = useApp();
  const [models, setModels] = useState<any[]>([]);
  const [modules, setModules] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([api.getModels(), api.getCognitiveModules()])
      .then(([m, cm]) => {
        setModels(m);
        setModules(cm);
      })
      .catch((err) => notify("error", err.message));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
          <Cpu className="w-5 h-5 text-[#22D3EE]" />
          {t("mod_title")}
        </h1>
        <p className="text-xs text-[#94A3B8] mt-1">{t("mod_subtitle")}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {models.map((m) => (
          <div key={m.id} className="mt-panel p-5 space-y-2.5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-sm font-bold text-[#F1F5F9]">
                <Cpu className="w-4 h-4 text-[#22D3EE]" /> {m.name}
              </div>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-[#10B981]/15 text-[#10B981] border border-[#10B981]/30">
                v{m.version} • {m.status}
              </span>
            </div>
            <div className="text-xs text-[#94A3B8]">Type: {m.model_type}</div>
            <div className="text-[11px] font-mono text-[#C084FC] bg-[#070B18] p-3 rounded-xl border border-[#24324B] overflow-x-auto">
              {JSON.stringify(m.config)}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-panel p-5 space-y-3">
        <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("mod_formulations")}</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {modules.map((mod) => (
            <div key={mod.id} className="p-4 rounded-xl bg-[#070B18]/80 border border-[#24324B] text-xs space-y-1.5">
              <div className="flex justify-between font-semibold">
                <span className="text-[#F1F5F9]">{mod.name}</span>
                <span className="text-[#22D3EE] font-mono">v{mod.version}</span>
              </div>
              <div className="text-[#94A3B8] leading-relaxed">{mod.description}</div>
              <div className="font-mono text-[11px] text-[#C084FC] bg-[#101A30] px-2.5 py-1.5 rounded-lg border border-[#24324B]">
                {mod.mathematical_model}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
