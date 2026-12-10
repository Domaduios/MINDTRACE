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
        <h1 className="text-xl font-bold text-[#F1F5F9]">{t("mod_title")}</h1>
        <p className="text-xs text-[#94A3B8]">
          {t("mod_subtitle")}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {models.map((m) => (
          <div key={m.id} className="mt-panel p-5 space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-sm font-bold text-[#F1F5F9]">
                <Cpu className="w-4 h-4 text-[#22D3EE]" /> {m.name}
              </div>
              <span className="px-2 py-0.5 rounded text-[10px] bg-[#10B981]/15 text-[#10B981]">
                v{m.version} • {m.status}
              </span>
            </div>
            <div className="text-xs text-[#94A3B8]">Type: {m.model_type}</div>
            <div className="text-[11px] font-mono text-[#C084FC] bg-[#0B1224] p-2 rounded border border-[#24324B]">
              {JSON.stringify(m.config)}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-panel p-5 space-y-3">
        <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("mod_formulations")}</h2>
        <div className="space-y-2">
          {modules.map((mod) => (
            <div key={mod.id} className="p-3 rounded-lg bg-[#0B1224] border border-[#24324B] text-xs space-y-1">
              <div className="flex justify-between font-semibold">
                <span>{mod.name}</span>
                <span className="text-[#22D3EE]">v{mod.version}</span>
              </div>
              <div className="text-[#94A3B8]">{mod.description}</div>
              <div className="font-mono text-[11px] text-[#8B5CF6]">{mod.mathematical_model}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
