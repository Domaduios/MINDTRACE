import React, { createContext, useContext, useEffect, useState } from "react";
import { Language, translations } from "../i18n/translations";

interface Toast {
  id: string;
  type: "success" | "error" | "info";
  message: string;
}

interface AppContextValue {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: (key: string) => string;
  activeSimulationId: string | null;
  setActiveSimulationId: (id: string | null) => void;
  searchQuery: string;
  setSearchQuery: (q: string) => void;
  notify: (type: "success" | "error" | "info", message: string) => void;
}

const AppContext = createContext<AppContextValue | null>(null);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [language, setLanguageState] = useState<Language>(
    () => (localStorage.getItem("mindtrace_lang") as Language) || "en"
  );
  const [activeSimulationId, setActiveSimulationId] = useState<string | null>(
    () => localStorage.getItem("mindtrace_active_sim")
  );
  const [searchQuery, setSearchQuery] = useState("");
  const [toasts, setToasts] = useState<Toast[]>([]);

  const setLanguage = (lang: Language) => {
    setLanguageState(lang);
    localStorage.setItem("mindtrace_lang", lang);
  };

  useEffect(() => {
    document.documentElement.dir = language === "ar" ? "rtl" : "ltr";
    document.documentElement.lang = language;
  }, [language]);

  useEffect(() => {
    if (activeSimulationId) {
      localStorage.setItem("mindtrace_active_sim", activeSimulationId);
    }
  }, [activeSimulationId]);

  const t = (key: string): string => {
    return translations[language]?.[key] || translations.en[key] || key;
  };

  const notify = (type: "success" | "error" | "info", message: string) => {
    const id = Math.random().toString(36).slice(2);
    setToasts((prev) => {
      if (prev.some((item) => item.type === type && item.message === message)) {
        return prev;
      }
      return [...prev, { id, type, message }];
    });
    setTimeout(() => {
      setToasts((prev) => prev.filter((item) => item.id !== id));
    }, 4500);
  };

  return (
    <AppContext.Provider
      value={{
        language,
        setLanguage,
        t,
        activeSimulationId,
        setActiveSimulationId,
        searchQuery,
        setSearchQuery,
        notify,
      }}
    >
      {children}
      {/* Toast Notifications */}
      <div className="fixed bottom-5 end-5 z-50 flex flex-col gap-2.5 max-w-sm">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className={`px-4 py-3 rounded-xl border text-sm font-medium shadow-2xl backdrop-blur-xl transition-all ${
              toast.type === "success"
                ? "bg-[#0F172A]/95 border-[#10B981]/50 text-[#10B981]"
                : toast.type === "error"
                ? "bg-[#0F172A]/95 border-[#EF4444]/50 text-[#EF4444]"
                : "bg-[#0F172A]/95 border-[#22D3EE]/50 text-[#22D3EE]"
            }`}
          >
            {toast.message}
          </div>
        ))}
      </div>
    </AppContext.Provider>
  );
};

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
