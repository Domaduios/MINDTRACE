import React, { useEffect, useRef, useState } from "react";
import { NavLink, useLocation } from "react-router-dom";
import {
  Activity,
  BarChart3,
  BookOpen,
  Brain,
  ChevronDown,
  Cpu,
  Database,
  FileText,
  FlaskConical,
  GitCompare,
  Globe,
  HelpCircle,
  LayoutDashboard,
  Menu,
  Network,
  Scale,
  Search,
  Settings,
  Sliders,
  X,
} from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";
import { NeuralBrainLogo } from "./NeuralBrainLogo";

const PRIMARY_NAV = [
  { path: "/", key: "nav_dashboard", icon: LayoutDashboard },
  { path: "/scenarios", key: "nav_scenarios", icon: Sliders },
  { path: "/studio", key: "nav_studio", icon: Brain },
  { path: "/agents", key: "nav_agents", icon: Network },
  { path: "/decisions", key: "nav_decisions", icon: Scale },
];

const LABS_NAV = [
  { path: "/memory", key: "nav_memory", icon: Database },
  { path: "/what-if", key: "nav_whatif", icon: GitCompare },
  { path: "/experiments", key: "nav_experiments", icon: FlaskConical },
];

const RESEARCH_NAV = [
  { path: "/analytics", key: "nav_analytics", icon: BarChart3 },
  { path: "/domains", key: "nav_domains", icon: BookOpen },
  { path: "/models", key: "nav_models", icon: Cpu },
  { path: "/reports", key: "nav_reports", icon: FileText },
  { path: "/settings", key: "nav_settings", icon: Settings },
  { path: "/help", key: "nav_help", icon: HelpCircle },
];

const ALL_NAV = [...PRIMARY_NAV, ...LABS_NAV, ...RESEARCH_NAV];

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { t, language, setLanguage, searchQuery, setSearchQuery } = useApp();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [openMenu, setOpenMenu] = useState<"labs" | "research" | null>(null);
  const [apiOnline, setApiOnline] = useState<boolean | null>(null);
  const location = useLocation();
  const navRef = useRef<HTMLDivElement>(null);

  const currentNav = ALL_NAV.find((n) => n.path === location.pathname);
  const pageTitle = currentNav ? t(currentNav.key) : "MINDTRACE";
  const isLabsActive = LABS_NAV.some((item) => item.path === location.pathname);
  const isResearchActive = RESEARCH_NAV.some((item) => item.path === location.pathname);

  useEffect(() => {
    setOpenMenu(null);
    setMobileOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (navRef.current && !navRef.current.contains(e.target as Node)) {
        setOpenMenu(null);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  useEffect(() => {
    let active = true;
    const checkHealth = () => {
      api
        .health()
        .then((res) => {
          if (!active) return;
          setApiOnline(res?.status === "healthy" && res?.database === "connected");
        })
        .catch(() => {
          if (active) setApiOnline(false);
        });
    };
    checkHealth();
    const timer = setInterval(checkHealth, 30000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [location.pathname]);

  return (
    <div className="min-h-screen flex flex-col bg-[#070B18] text-[#F1F5F9]">
      {/* Top Navigation Bar */}
      <header
        ref={navRef}
        className="sticky top-0 z-40 border-b border-[#24324B]/80 bg-[#070B18]/85 backdrop-blur-xl"
      >
        <div className="max-w-[1600px] mx-auto px-4 lg:px-6 h-16 flex items-center justify-between gap-3">
          {/* Brand Identity */}
          <div className="flex items-center gap-3 shrink-0">
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              className="xl:hidden p-2 rounded-xl border border-[#24324B] bg-[#0B1224] text-[#94A3B8] hover:text-[#F1F5F9]"
              aria-label="Toggle navigation menu"
            >
              {mobileOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
            </button>
            <NavLink to="/" className="flex items-center gap-2.5 group">
              <div className="p-1.5 rounded-xl bg-[#101A30] border border-[#24324B] group-hover:border-[#22D3EE]/50 transition-colors">
                <NeuralBrainLogo size={28} />
              </div>
              <div className="leading-tight">
                <div className="text-sm font-bold tracking-wider text-[#F1F5F9] flex items-center gap-1.5">
                  MINDTRACE
                  <span className="hidden sm:inline-block text-[9px] px-1.5 py-0.5 rounded-md bg-[#3B82F6]/15 text-[#22D3EE] border border-[#3B82F6]/30 font-semibold">
                    AI311
                  </span>
                </div>
                <div className="text-[10px] text-[#94A3B8] tracking-wide hidden sm:block">
                  {language === "ar" ? "منصة المحاكاة المعرفية والوكلاء" : "Cognitive Simulation Platform"}
                </div>
              </div>
            </NavLink>
          </div>

          {/* Desktop Horizontal Navigation */}
          <nav className="hidden xl:flex items-center gap-1" aria-label="Primary Navigation">
            {PRIMARY_NAV.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === "/"}
                  className={({ isActive }) =>
                    `flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
                      isActive
                        ? "bg-[#3B82F6]/20 text-[#22D3EE] border border-[#3B82F6]/40 shadow-sm shadow-blue-500/10"
                        : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#101A30] border border-transparent"
                    }`
                  }
                >
                  <Icon className="w-3.5 h-3.5 shrink-0" />
                  <span>{t(item.key)}</span>
                </NavLink>
              );
            })}

            {/* Labs Dropdown */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setOpenMenu(openMenu === "labs" ? null : "labs")}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium transition-all border ${
                  isLabsActive || openMenu === "labs"
                    ? "bg-[#8B5CF6]/15 text-[#C084FC] border-[#8B5CF6]/40"
                    : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#101A30] border-transparent"
                }`}
              >
                <FlaskConical className="w-3.5 h-3.5" />
                <span>{language === "ar" ? "المختبرات والذاكرة" : "Cognition & Labs"}</span>
                <ChevronDown className={`w-3.5 h-3.5 transition-transform ${openMenu === "labs" ? "rotate-180" : ""}`} />
              </button>
              {openMenu === "labs" && (
                <div className="absolute top-full mt-2 start-0 w-56 rounded-xl bg-[#0B1224] border border-[#24324B] shadow-2xl p-1.5 z-50">
                  {LABS_NAV.map((item) => {
                    const Icon = item.icon;
                    return (
                      <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) =>
                          `flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium transition-colors ${
                            isActive
                              ? "bg-[#3B82F6]/20 text-[#22D3EE]"
                              : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#15213A]"
                          }`
                        }
                      >
                        <Icon className="w-3.5 h-3.5 shrink-0" />
                        <span>{t(item.key)}</span>
                      </NavLink>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Research & System Dropdown */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setOpenMenu(openMenu === "research" ? null : "research")}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium transition-all border ${
                  isResearchActive || openMenu === "research"
                    ? "bg-[#3B82F6]/20 text-[#22D3EE] border-[#3B82F6]/40"
                    : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#101A30] border-transparent"
                }`}
              >
                <BarChart3 className="w-3.5 h-3.5" />
                <span>{language === "ar" ? "التحليلات والنظام" : "Research & System"}</span>
                <ChevronDown
                  className={`w-3.5 h-3.5 transition-transform ${openMenu === "research" ? "rotate-180" : ""}`}
                />
              </button>
              {openMenu === "research" && (
                <div className="absolute top-full mt-2 end-0 w-56 rounded-xl bg-[#0B1224] border border-[#24324B] shadow-2xl p-1.5 z-50">
                  {RESEARCH_NAV.map((item) => {
                    const Icon = item.icon;
                    return (
                      <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) =>
                          `flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium transition-colors ${
                            isActive
                              ? "bg-[#3B82F6]/20 text-[#22D3EE]"
                              : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#15213A]"
                          }`
                        }
                      >
                        <Icon className="w-3.5 h-3.5 shrink-0" />
                        <span>{t(item.key)}</span>
                      </NavLink>
                    );
                  })}
                </div>
              )}
            </div>
          </nav>

          {/* Right Controls: Search, Language, Engine Status */}
          <div className="flex items-center gap-2">
            <div className="relative hidden md:block">
              <Search className="w-3.5 h-3.5 text-[#64748B] absolute start-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t("searchPlaceholder")}
                className="w-44 lg:w-56 bg-[#0B1224] border border-[#24324B] rounded-xl ps-8 pe-3 py-1.5 text-xs text-[#F1F5F9] placeholder-[#64748B] focus:outline-none focus:border-[#22D3EE]/60"
              />
            </div>

            <button
              type="button"
              onClick={() => setLanguage(language === "en" ? "ar" : "en")}
              className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl bg-[#0B1224] border border-[#24324B] hover:border-[#22D3EE]/50 text-xs font-medium text-[#F1F5F9] transition-colors"
              title="Toggle Language"
            >
              <Globe className="w-3.5 h-3.5 text-[#22D3EE]" />
              <span>{language === "en" ? "AR" : "EN"}</span>
            </button>

            <div
              className="hidden sm:flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl bg-[#0B1224] border border-[#24324B] text-[11px]"
              title={apiOnline ? "Backend API Online" : "Backend API Status"}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  apiOnline === true
                    ? "bg-[#10B981] shadow-[0_0_8px_#10B981]"
                    : apiOnline === false
                    ? "bg-[#EF4444]"
                    : "bg-[#F59E0B] animate-pulse"
                }`}
              />
              <Activity className="w-3 h-3 text-[#94A3B8]" />
              <span className="text-[#94A3B8] hidden lg:inline">
                {apiOnline === true
                  ? language === "ar"
                    ? "متصل"
                    : "Live"
                  : apiOnline === false
                  ? language === "ar"
                    ? "غير متصل"
                    : "Offline"
                  : "..."}
              </span>
            </div>
          </div>
        </div>

        {/* Mobile / Tablet Navigation Drawer */}
        {mobileOpen && (
          <div className="xl:hidden border-t border-[#24324B] bg-[#0A1020] px-4 py-3 space-y-3 max-h-[80vh] overflow-y-auto">
            <div className="relative md:hidden">
              <Search className="w-3.5 h-3.5 text-[#64748B] absolute start-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t("searchPlaceholder")}
                className="w-full bg-[#070B18] border border-[#24324B] rounded-xl ps-8 pe-3 py-2 text-xs text-[#F1F5F9] placeholder-[#64748B]"
              />
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-1.5">
              {ALL_NAV.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    end={item.path === "/"}
                    className={({ isActive }) =>
                      `flex items-center gap-2 px-3 py-2 rounded-xl text-xs font-medium transition-colors ${
                        isActive
                          ? "bg-[#3B82F6]/20 text-[#22D3EE] border border-[#3B82F6]/40"
                          : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#15213A]"
                      }`
                    }
                  >
                    <Icon className="w-3.5 h-3.5 shrink-0" />
                    <span className="truncate">{t(item.key)}</span>
                  </NavLink>
                );
              })}
            </div>
          </div>
        )}
      </header>

      {/* Breadcrumb & Active Route Strip */}
      <div className="border-b border-[#24324B]/40 bg-[#0B1224]/40">
        <div className="max-w-[1600px] mx-auto px-4 lg:px-6 py-2 flex items-center justify-between text-[11px] text-[#94A3B8]">
          <div className="flex items-center gap-2">
            <span className="text-[#22D3EE] font-semibold">MINDTRACE</span>
            <span>/</span>
            <span className="text-[#F1F5F9] font-medium">{pageTitle}</span>
          </div>
          <div className="hidden sm:flex items-center gap-3 text-[10px] text-[#64748B]">
            <span>{language === "ar" ? "9 وحدات معرفية • 10 وكلاء • 10 مجالات" : "9 Cognitive Modules • 10 Agents • 10 Domains"}</span>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="flex-1 max-w-[1600px] w-full mx-auto px-4 lg:px-6 py-6 mt-animate-in">
        {children}
      </main>

      {/* Clean Research Footer */}
      <footer className="border-t border-[#24324B]/50 bg-[#070B18]/80 py-4 px-4 lg:px-6">
        <div className="max-w-[1600px] mx-auto flex flex-col sm:flex-row items-center justify-between gap-2 text-[11px] text-[#64748B]">
          <div>
            MINDTRACE — Computational Cognitive Simulation & Multi-Agent Intelligence Platform
          </div>
          <div>
            {language === "ar" ? "بيئة بحثية مفتوحة للعلوم المعرفية الحسابية" : "Open Computational Cognitive Sciences Research Environment"}
          </div>
        </div>
      </footer>
    </div>
  );
};
