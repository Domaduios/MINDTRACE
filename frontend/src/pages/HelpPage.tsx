import React from "react";
import { HelpCircle, ShieldAlert } from "lucide-react";
import { useApp } from "../context/AppContext";

export const HelpPage: React.FC = () => {
  const { t } = useApp();
  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-xl font-bold text-[#F1F5F9] flex items-center gap-2">
          <HelpCircle className="w-5 h-5 text-[#22D3EE]" /> {t("help_title")}
        </h1>
        <p className="text-xs text-[#94A3B8]">
          {t("help_subtitle")}
        </p>
      </div>

      <div className="mt-panel p-5 space-y-3 text-xs text-[#94A3B8] leading-relaxed">
        <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("help_sec1Title")}</h2>
        <p>{t("help_sec1Body")}</p>
      </div>

      <div className="mt-panel p-5 space-y-3 text-xs text-[#94A3B8] leading-relaxed">
        <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("help_sec2Title")}</h2>
        <p>{t("help_sec2Body")}</p>
      </div>

      <div className="mt-panel p-5 space-y-3 text-xs text-[#F59E0B] border-[#F59E0B]/40">
        <h2 className="text-sm font-semibold flex items-center gap-2">
          <ShieldAlert className="w-4 h-4" /> {t("help_sec3Title")}
        </h2>
        <ul className="list-disc ps-5 space-y-1">
          <li>{t("help_lim1")}</li>
          <li>{t("help_lim2")}</li>
          <li>{t("help_lim3")}</li>
          <li>{t("help_lim4")}</li>
        </ul>
      </div>
    </div>
  );
};
