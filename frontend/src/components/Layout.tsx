import React, { useState } from "react";
import { NavLink, useLocation } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Bell,
  BookOpen,
  Brain,
  ChevronLeft,
  ChevronRight,
  Cpu,
  Database,
  FileText,
  FlaskConical,
  GitCompare,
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
import { useApp } from "../context/AppContext";
import { NeuralBrainLogo } from "./NeuralBrainLogo";

const NAV_ITEMS = [
  { path: "/", key: "nav_dashboard", icon: LayoutDashboard },
  { path: "/scenarios", key: "nav_scenarios", icon: Sliders },
  { path: "/studio", key: "nav_studio", icon: Brain },
  { path: "/agents", key: "nav_agents", icon: Network },
  { path: "/memory", key: "nav_memory", icon: Database },
  { path: "/decisions", key: "nav_decisions", icon: Scale },
  { path: "/what-if", key: "nav_whatif", icon: GitCompare },
  { path: "/experiments", key: "nav_experiments", icon: FlaskConical },
  { path: "/analytics", key: "nav_analytics", icon: BarChart3 },
  { path: "/domains", key: "nav_domains", icon: BookOpen },
  { path: "/models", key: "nav_models", icon: Cpu },
  { path: "/reports", key: "nav_reports", icon: FileText },
];

const BOTTOM_NAV = [
  { path: "/settings", key: "nav_settings", icon: Settings },
  { path: "/help", key: "nav_help", icon: HelpCircle },
];

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { t, language, setLanguage, searchQuery, setSearchQuery, user } = useApp();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const location = useLocation();

  const currentNav = [...NAV_ITEMS, ...BOTTOM_NAV].find((n) => n.path === location.pathname);
  const pageTitle = currentNav ? t(currentNav.key) : "MINDTRACE";

  const renderLinks = (isMobile = false) => (
    <div className="flex flex-col h-full justify-between py-3">
      <div className="space-y-1 px-2">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              onClick={() => isMobile && setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-[#3B82F6]/20 text-[#22D3EE] border border-[#3B82F6]/40"
                    : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#15213A]"
                }`
              }
              title={collapsed ? t(item.key) : undefined}
            >
              <Icon className="w-4 h-4 shrink-0" />
              {(!collapsed || isMobile) && <span className="truncate">{t(item.key)}</span>}
            </NavLink>
          );
        })}
      </div>

      <div className="space-y-1 px-2 pt-3 border-t border-[#24324B]">
        {BOTTOM_NAV.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              onClick={() => isMobile && setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-[#3B82F6]/20 text-[#22D3EE] border border-[#3B82F6]/40"
                    : "text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#15213A]"
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              {(!collapsed || isMobile) && <span className="truncate">{t(item.key)}</span>}
            </NavLink>
          );
        })}
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[#070B18] text-[#F1F5F9]">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden md:flex flex-col bg-[#0A1020] border-e border-[#24324B] transition-all duration-200 shrink-0 ${
          collapsed ? "w-16" : "w-60"
        }`}
      >
        <div className="h-16 flex items-center justify-between px-3 border-b border-[#24324B]">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <NeuralBrainLogo size={32} className="shrink-0" />
            {!collapsed && (
              <div className="leading-tight">
                <div className="text-sm font-bold tracking-wider text-[#F1F5F9]">MINDTRACE</div>
                <div className="text-[10px] text-[#22D3EE] tracking-wide">COGNITIVE LAB</div>
              </div>
            )}
          </div>
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="p-1 rounded-md text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#15213A]"
            aria-label="Toggle sidebar"
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        </div>
        <div className="flex-1 overflow-y-auto">{renderLinks(false)}</div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 md:hidden flex">
          <div className="fixed inset-0 bg-black/60" onClick={() => setMobileOpen(false)} />
          <aside className="relative w-64 bg-[#0A1020] border-e border-[#24324B] flex flex-col z-50">
            <div className="h-16 flex items-center justify-between px-4 border-b border-[#24324B]">
              <div className="flex items-center gap-2">
                <NeuralBrainLogo size={28} />
                <span className="font-bold tracking-wider">MINDTRACE</span>
              </div>
              <button onClick={() => setMobileOpen(false)} className="text-[#94A3B8]">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto">{renderLinks(true)}</div>
          </aside>
        </div>
      )}

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Bar */}
        <header className="h-16 bg-[#0B1224] border-b border-[#24324B] flex items-center justify-between px-4 lg:px-6 gap-4 shrink-0">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setMobileOpen(true)}
              className="md:hidden p-2 rounded-lg text-[#94A3B8] hover:bg-[#15213A]"
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="hidden sm:flex items-center gap-2 text-xs text-[#94A3B8]">
              <span>MINDTRACE</span>
              <span>/</span>
              <span className="text-[#F1F5F9] font-medium">{pageTitle}</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="relative hidden sm:block w-64 lg:w-80">
              <Search className="w-4 h-4 text-[#94A3B8] absolute start-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t("searchPlaceholder")}
                className="w-full bg-[#101A30] border border-[#24324B] rounded-lg ps-9 pe-3 py-1.5 text-sm text-[#F1F5F9] placeholder-[#94A3B8] focus:outline-none focus:border-[#3B82F6]"
              />
            </div>

            <button
              onClick={() => setLanguage(language === "en" ? "ar" : "en")}
              className="px-2.5 py-1.5 rounded-lg bg-[#101A30] border border-[#24324B] text-xs font-medium text-[#22D3EE] hover:bg-[#15213A]"
              title="Switch Language (EN / AR)"
            >
              {language === "en" ? "AR" : "EN"}
            </button>

            <div className="relative">
              <button
                onClick={() => setNotifOpen(!notifOpen)}
                className="p-2 rounded-lg bg-[#101A30] border border-[#24324B] text-[#94A3B8] hover:text-[#F1F5F9]"
                aria-label="Notifications"
              >
                <Bell className="w-4 h-4" />
              </button>
              {notifOpen && (
                <div className="absolute end-0 mt-2 w-72 mt-panel-elevated p-3 shadow-xl z-30">
                  <div className="text-xs font-semibold text-[#F1F5F9] mb-2 flex items-center gap-1.5">
                    <Activity className="w-3.5 h-3.5 text-[#22D3EE]" /> {t("sysStatus")}
                  </div>
                  <p className="text-xs text-[#94A3B8]">
                    {t("sysStatusDesc")}
                  </p>
                </div>
              )}
            </div>

            <div className="flex items-center gap-2 ps-2 border-s border-[#24324B]">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-[#3B82F6] to-[#8B5CF6] flex items-center justify-center text-xs font-bold">
                {user?.full_name?.[0] || "D"}
              </div>
              <div className="hidden lg:block leading-tight">
                <div className="text-xs font-semibold text-[#F1F5F9]">{user?.full_name || "Dr. Scholar"}</div>
                <div className="text-[10px] text-[#94A3B8]">{t("labSubtitle")}</div>
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="flex-1 p-4 lg:p-6 overflow-y-auto">{children}</main>
      </div>
    </div>
  );
};
