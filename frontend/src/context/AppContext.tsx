import React, { createContext, useContext, useEffect, useState } from "react";
import { Language, translations } from "../i18n/translations";
import { api } from "../api/client";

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
  user: any;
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
  const [user, setUser] = useState<any>({ full_name: "Dr. Scholar", role: "lead_researcher" });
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

  useEffect(() => {
    api.me().then(setUser).catch(() => {});
  }, []);

  const t = (key: string): string => {
    return translations[language]?.[key] || translations.en[key] || key;
  };

  const notify = (type: "success" | "error" | "info", message: string) => {
    const id = Math.random().toString(36).slice(2);
    setToasts((prev) => [...prev, { id, type, message }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((item) => item.id !== id));
    }, 4000);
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
        user,
        notify,
      }}
    >
      {children}
      {/* Toast Notifications */}
      <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2 max-w-sm">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className={`px-4 py-3 rounded-lg border text-sm font-medium shadow-lg backdrop-blur-md transition-all ${
              toast.type === "success"
                ? "bg-[#101A30]/95 border-[#10B981]/60 text-[#10B981]"
                : toast.type === "error"
                ? "bg-[#101A30]/95 border-[#EF4444]/60 text-[#EF4444]"
                : "bg-[#101A30]/95 border-[#3B82F6]/60 text-[#22D3EE]"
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
