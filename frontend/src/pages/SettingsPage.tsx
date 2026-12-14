import React, { useEffect, useState } from "react";
import { Activity, Settings } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const SettingsPage: React.FC = () => {
  const { language, setLanguage, t, notify } = useApp();
  const [health, setHealth] = useState<any>(null);
  const [defaultSeed, setDefaultSeed] = useState<number>(() =>
    Number(localStorage.getItem("mindtrace_default_seed") || 42)
  );
  const [wmCap, setWmCap] = useState<number>(() =>
    Number(localStorage.getItem("mindtrace_wm_cap") || 7)
  );

  useEffect(() => {
    api.health().then(setHealth).catch(() => {});
  }, []);

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
          <Settings className="w-5 h-5 text-[#22D3EE]" />
          {t("nav_settings")}
        </h1>
        <p className="text-xs text-[#94A3B8] mt-1">{t("set_subtitle")}</p>
      </div>

      <div className="mt-panel p-5 space-y-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-[#F1F5F9]">
          <Settings className="w-4 h-4 text-[#22D3EE]" /> {t("set_locTitle")}
        </div>
        <div className="flex items-center justify-between gap-4">
          <div>
            <div className="text-xs font-medium">{t("language")}</div>
            <div className="text-[11px] text-[#94A3B8]">{t("set_locDesc")}</div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => setLanguage("en")}
              className={`px-3.5 py-1.5 rounded-xl text-xs border transition-colors ${
                language === "en"
                  ? "bg-[#3B82F6]/20 border-[#22D3EE] text-[#22D3EE]"
                  : "bg-[#070B18] border-[#24324B] text-[#94A3B8]"
              }`}
            >
              {t("english")}
            </button>
            <button
              onClick={() => setLanguage("ar")}
              className={`px-3.5 py-1.5 rounded-xl text-xs border transition-colors ${
                language === "ar"
                  ? "bg-[#3B82F6]/20 border-[#22D3EE] text-[#22D3EE]"
                  : "bg-[#070B18] border-[#24324B] text-[#94A3B8]"
              }`}
            >
              {t("arabic")}
            </button>
          </div>
        </div>
      </div>

      <div className="mt-panel p-5 space-y-4">
        <div className="text-sm font-semibold">{t("set_defaultsTitle")}</div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-[#94A3B8] mb-1.5">{t("set_seed")}</label>
            <input
              type="number"
              value={defaultSeed}
              onChange={(e) => setDefaultSeed(parseInt(e.target.value, 10))}
              className="mt-input"
            />
          </div>
          <div>
            <label className="block text-xs text-[#94A3B8] mb-1.5">{t("set_wmCap")}</label>
            <input
              type="number"
              min="3"
              max="9"
              value={wmCap}
              onChange={(e) => setWmCap(parseInt(e.target.value, 10))}
              className="mt-input"
            />
          </div>
        </div>
        <button
          onClick={() => {
            localStorage.setItem("mindtrace_default_seed", String(defaultSeed));
            localStorage.setItem("mindtrace_wm_cap", String(wmCap));
            notify("success", "Workstation preferences saved locally.");
          }}
          className="mt-btn-primary"
        >
          {t("set_savePrefs")}
        </button>
      </div>

      {health && (
        <div className="mt-panel p-5 space-y-2.5 text-xs">
          <div className="text-sm font-semibold flex items-center gap-2">
            <Activity className="w-4 h-4 text-[#10B981]" />
            {t("set_diagnostics")}
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-1">
            <div className="p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
              App: <span className="font-semibold">{health.app} v{health.version}</span>
            </div>
            <div className="p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
              Environment: <span className="font-semibold">{health.environment}</span>
            </div>
            <div className="p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
              Database: <span className="font-semibold text-[#10B981]">{health.database}</span>
            </div>
            <div className="p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
              LLM Adapter:{" "}
              <span className="font-semibold text-[#22D3EE]">
                {health.external_llm_enabled ? "Enabled" : "Disabled (Deterministic Local Mode)"}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
