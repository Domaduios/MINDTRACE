import React, { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle,
  Copy,
  FolderOpen,
  Layers,
  Play,
  Plus,
  RefreshCw,
  Sliders,
  Sparkles,
  Trash2,
} from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const ScenarioBuilderPage: React.FC = () => {
  const { setActiveSimulationId, notify, searchQuery, t } = useApp();
  const navigate = useNavigate();

  const [domains, setDomains] = useState<any[]>([]);
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [selectedDomain, setSelectedDomain] = useState("human_safety");
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [budget, setBudget] = useState(0.85);
  const [maxRisk, setMaxRisk] = useState(0.55);
  const [attentionCap, setAttentionCap] = useState(4);
  const [affectiveEnabled, setAffectiveEnabled] = useState(true);
  const [obsLabel, setObsLabel] = useState("Primary Hazard Signal");
  const [obsSeverity, setObsSeverity] = useState(0.8);
  const [obsUrgency, setObsUrgency] = useState(0.75);
  const [obsReliability, setObsReliability] = useState(0.9);
  const [validationMsg, setValidationMsg] = useState<string | null>(null);
  const [validationOk, setValidationOk] = useState<boolean>(true);
  const [runningId, setRunningId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const [d, s] = await Promise.all([api.getDomains(), api.getScenarios()]);
      setDomains(d);
      setScenarios(s);
      if (d.length && !d.some((item: any) => item.id === selectedDomain)) {
        setSelectedDomain(d[0].id);
      }
    } catch (err: any) {
      const msg = err?.message || "Failed to load domains and saved scenarios.";
      setLoadError(msg);
      notify("error", `Scenario Builder load error: ${msg}`);
    } finally {
      setLoading(false);
    }
  }, [notify, selectedDomain]);

  useEffect(() => {
    loadAll();
  }, []);

  const activeDomainObj = domains.find((d) => d.id === selectedDomain);

  const applyTemplate = (tpl: any) => {
    setName(tpl.name);
    setDescription(tpl.description);
    const p = tpl.payload || {};
    setBudget(p.constraints?.budget ?? 0.85);
    setMaxRisk(p.constraints?.max_risk ?? 0.55);
    setAttentionCap(p.parameters?.attention_capacity ?? 4);
    setAffectiveEnabled(p.parameters?.affective_enabled ?? true);
    if (p.observations?.[0]) {
      setObsLabel(p.observations[0].label);
      setObsSeverity(p.observations[0].severity ?? 0.8);
      setObsUrgency(p.observations[0].urgency ?? 0.75);
      setObsReliability(p.observations[0].reliability ?? 0.9);
    }
    notify("info", `Loaded template: ${tpl.name}`);
  };

  const openScenario = (sc: any) => {
    setSelectedDomain(sc.domain_id);
    setName(sc.name);
    setDescription(sc.description || "");
    setBudget(sc.constraints?.budget ?? 0.85);
    setMaxRisk(sc.constraints?.max_risk ?? 0.55);
    setAttentionCap(sc.parameters?.attention_capacity ?? 4);
    setAffectiveEnabled(sc.parameters?.affective_enabled ?? true);
    if (sc.observations?.[0]) {
      setObsLabel(sc.observations[0].label || "Primary Signal");
      setObsSeverity(sc.observations[0].severity ?? 0.8);
      setObsUrgency(sc.observations[0].urgency ?? 0.75);
      setObsReliability(sc.observations[0].reliability ?? 0.9);
    }
    setValidationMsg(null);
    notify("info", `Opened scenario: ${sc.name}`);
  };

  const buildPayload = () => ({
    domain_id: selectedDomain,
    name: name || `${selectedDomain} Custom Scenario`,
    description: description || "User-configured cognitive simulation scenario",
    observations: [
      {
        id: "obs_primary",
        source: "workstation_input",
        label: obsLabel,
        category: selectedDomain,
        value: obsSeverity,
        severity: Number(obsSeverity),
        urgency: Number(obsUrgency),
        reliability: Number(obsReliability),
      },
    ],
    goals: [{ id: "G1", name: "Optimize outcome under constraints", category: selectedDomain, importance: 0.9 }],
    constraints: { budget: Number(budget), max_risk: Number(maxRisk) },
    parameters: { attention_capacity: Number(attentionCap), affective_enabled: affectiveEnabled },
  });

  const handleValidate = async () => {
    try {
      const res = await api.validateScenario(buildPayload());
      setValidationOk(res.valid);
      if (res.valid) {
        setValidationMsg("Valid scenario configuration.");
        notify("success", "Scenario validated successfully.");
      } else {
        setValidationMsg(res.errors.join("; "));
        notify("error", res.errors.join("; "));
      }
    } catch (err: any) {
      notify("error", `Validation failed: ${err.message}`);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.createScenario(buildPayload());
      notify("success", "Scenario saved.");
      setName("");
      await loadAll();
    } catch (err: any) {
      notify("error", `Save failed: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  const handleRun = async (scenarioId: string) => {
    setRunningId(scenarioId);
    try {
      const run = await api.runSimulation({ scenario_id: scenarioId, random_seed: 42 });
      setActiveSimulationId(run.id);
      notify("success", `Simulation completed (${run.duration_ms} ms). Opening Cognitive Studio...`);
      navigate("/studio");
    } catch (err: any) {
      notify("error", `Simulation failed: ${err.message}`);
    } finally {
      setRunningId(null);
    }
  };

  const filteredScenarios = scenarios.filter(
    (sc) =>
      !searchQuery ||
      sc.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      sc.domain_id.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
            <Sliders className="w-5 h-5 text-[#22D3EE]" />
            {t("sc_title")}
          </h1>
          <p className="text-xs text-[#94A3B8] mt-1">{t("sc_subtitle")}</p>
        </div>
        <button
          type="button"
          onClick={loadAll}
          disabled={loading}
          className="mt-btn-secondary self-start sm:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          Refresh
        </button>
      </div>

      {loadError && (
        <div className="mt-panel p-4 border-[#EF4444]/50 bg-[#EF4444]/10 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-start gap-2.5 text-xs text-[#FCA5A5]">
            <AlertTriangle className="w-4 h-4 text-[#EF4444] shrink-0 mt-0.5" />
            <div>
              <div className="font-semibold text-[#F1F5F9]">Unable to load Scenario Builder data</div>
              <div className="mt-0.5">{loadError}</div>
            </div>
          </div>
          <button type="button" onClick={loadAll} className="mt-btn-secondary border-[#EF4444]/40 text-[#FCA5A5] shrink-0">
            <RefreshCw className="w-3.5 h-3.5" /> Retry
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Scenario Configuration Form */}
        <form onSubmit={handleCreate} className="mt-panel p-6 lg:col-span-2 space-y-5">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-[#94A3B8] mb-1.5">{t("sc_domain")}</label>
              <select
                value={selectedDomain}
                onChange={(e) => setSelectedDomain(e.target.value)}
                disabled={loading || domains.length === 0}
                className="mt-input text-sm"
              >
                {loading && domains.length === 0 ? (
                  <option value="">Loading domains...</option>
                ) : domains.length === 0 ? (
                  <option value="">No domains loaded</option>
                ) : (
                  domains.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name}
                    </option>
                  ))
                )}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-[#94A3B8] mb-1.5">{t("sc_name")}</label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder={t("sc_namePlaceholder")}
                className="mt-input text-sm"
              />
            </div>
          </div>

          {activeDomainObj?.templates?.length > 0 && (
            <div className="p-3.5 rounded-xl bg-[#070B18]/70 border border-[#24324B] space-y-2">
              <div className="text-[11px] font-semibold text-[#94A3B8] flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-[#22D3EE]" />
                {t("sc_loadTemplate")}
              </div>
              <div className="flex flex-wrap gap-2">
                {activeDomainObj.templates.map((tpl: any) => (
                  <button
                    key={tpl.id}
                    type="button"
                    onClick={() => applyTemplate(tpl)}
                    className="px-3 py-1.5 rounded-lg bg-[#101A30] hover:bg-[#15213A] border border-[#24324B] hover:border-[#22D3EE]/50 text-xs text-[#22D3EE] transition-colors"
                  >
                    {tpl.name}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-medium text-[#94A3B8] mb-1.5">{t("sc_description")}</label>
            <textarea
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder={t("sc_descPlaceholder")}
              className="mt-input text-sm"
            />
          </div>

          {/* Primary Observation Card */}
          <div className="p-4 rounded-xl bg-[#070B18]/80 border border-[#24324B] space-y-3">
            <div className="text-xs font-semibold text-[#F1F5F9] flex items-center gap-2">
              <Layers className="w-3.5 h-3.5 text-[#8B5CF6]" />
              {t("sc_primaryObs")}
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
              <div className="sm:col-span-2">
                <label className="block text-[11px] text-[#94A3B8] mb-1">{t("sc_label")}</label>
                <input
                  type="text"
                  value={obsLabel}
                  onChange={(e) => setObsLabel(e.target.value)}
                  className="mt-input"
                />
              </div>
              <div>
                <label className="block text-[11px] text-[#94A3B8] mb-1">
                  {t("sc_severity")} ({obsSeverity.toFixed(2)})
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={obsSeverity}
                  onChange={(e) => setObsSeverity(parseFloat(e.target.value))}
                  className="w-full accent-[#22D3EE] mt-2"
                />
              </div>
              <div>
                <label className="block text-[11px] text-[#94A3B8] mb-1">
                  {t("sc_urgency")} ({obsUrgency.toFixed(2)})
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={obsUrgency}
                  onChange={(e) => setObsUrgency(parseFloat(e.target.value))}
                  className="w-full accent-[#8B5CF6] mt-2"
                />
              </div>
            </div>
          </div>

          {/* Constraints & Cognitive Parameters */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs text-[#94A3B8] mb-1.5">{t("sc_budget")}</label>
              <input
                type="number"
                step="0.05"
                min="0.1"
                max="5"
                value={budget}
                onChange={(e) => setBudget(parseFloat(e.target.value))}
                className="mt-input text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-[#94A3B8] mb-1.5">{t("sc_maxRisk")}</label>
              <input
                type="number"
                step="0.05"
                min="0.1"
                max="1"
                value={maxRisk}
                onChange={(e) => setMaxRisk(parseFloat(e.target.value))}
                className="mt-input text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-[#94A3B8] mb-1.5">{t("sc_attentionCap")}</label>
              <input
                type="number"
                min="1"
                max="10"
                value={attentionCap}
                onChange={(e) => setAttentionCap(parseInt(e.target.value, 10))}
                className="mt-input text-sm"
              />
            </div>
            <div className="flex items-end pb-2">
              <label className="inline-flex items-center gap-2 text-xs text-[#F1F5F9] cursor-pointer">
                <input
                  type="checkbox"
                  checked={affectiveEnabled}
                  onChange={(e) => setAffectiveEnabled(e.target.checked)}
                  className="rounded border-[#24324B] accent-[#22D3EE]"
                />
                {t("sc_affective")}
              </label>
            </div>
          </div>

          {validationMsg && (
            <div
              className={`text-xs px-3.5 py-2.5 rounded-xl border ${
                validationOk
                  ? "bg-[#10B981]/10 border-[#10B981]/30 text-[#10B981]"
                  : "bg-[#EF4444]/10 border-[#EF4444]/30 text-[#EF4444]"
              }`}
            >
              {validationMsg}
            </div>
          )}

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <button type="button" onClick={handleValidate} className="mt-btn-secondary">
              <CheckCircle className="w-4 h-4 text-[#10B981]" /> {t("sc_validate")}
            </button>
            <button type="submit" disabled={saving} className="mt-btn-primary">
              <Plus className="w-4 h-4" /> {saving ? "Saving..." : t("sc_save")}
            </button>
          </div>
        </form>

        {/* Saved Scenarios List */}
        <div className="mt-panel p-5 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-[#F1F5F9]">
              {t("sc_savedList")} {loading || loadError ? "" : `(${filteredScenarios.length})`}
            </h2>
          </div>
          <div className="space-y-3 max-h-[560px] overflow-y-auto pe-1 flex-1">
            {loading ? (
              <div className="space-y-2.5">
                {Array.from({ length: 3 }).map((_, idx) => (
                  <div key={idx} className="h-24 rounded-xl bg-[#070B18]/70 border border-[#24324B] animate-pulse" />
                ))}
              </div>
            ) : loadError ? (
              <div className="text-center py-10 space-y-3">
                <AlertTriangle className="w-6 h-6 text-[#EF4444] mx-auto" />
                <div className="text-xs text-[#FCA5A5]">Failed to load saved scenarios.</div>
                <button type="button" onClick={loadAll} className="mt-btn-secondary">
                  <RefreshCw className="w-3.5 h-3.5" /> Retry
                </button>
              </div>
            ) : filteredScenarios.length === 0 ? (
              <div className="text-center py-10 text-xs text-[#94A3B8]">
                No scenarios match your current filter.
              </div>
            ) : (
              filteredScenarios.map((sc) => (
                <div
                  key={sc.id}
                  className="p-3.5 rounded-xl bg-[#070B18]/80 border border-[#24324B] hover:border-[#3B82F6]/40 transition-all space-y-2.5"
                >
                  <div>
                    <div className="text-xs font-semibold text-[#F1F5F9]">{sc.name}</div>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-[10px] px-2 py-0.5 rounded-md bg-[#101A30] border border-[#24324B] text-[#94A3B8]">
                        {sc.domain_id}
                      </span>
                      {sc.is_demo && (
                        <span className="text-[10px] px-2 py-0.5 rounded-md bg-[#3B82F6]/15 text-[#22D3EE]">
                          Demo
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => handleRun(sc.id)}
                      disabled={runningId === sc.id}
                      className="flex-1 mt-btn-primary py-1.5"
                    >
                      <Play className="w-3.5 h-3.5" />
                      {runningId === sc.id ? t("running") : "Run"}
                    </button>
                    <button
                      type="button"
                      onClick={() => openScenario(sc)}
                      className="p-2 rounded-xl bg-[#101A30] border border-[#24324B] text-[#94A3B8] hover:text-[#22D3EE]"
                      title="Open in Builder"
                    >
                      <FolderOpen className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={async () => {
                        try {
                          await api.duplicateScenario(sc.id);
                          notify("success", "Scenario duplicated");
                          loadAll();
                        } catch (err: any) {
                          notify("error", `Duplicate failed: ${err.message}`);
                        }
                      }}
                      className="p-2 rounded-xl bg-[#101A30] border border-[#24324B] text-[#94A3B8] hover:text-[#F1F5F9]"
                      title="Duplicate"
                    >
                      <Copy className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={async () => {
                        try {
                          await api.deleteScenario(sc.id);
                          notify("info", "Scenario deleted");
                          loadAll();
                        } catch (err: any) {
                          notify("error", `Delete failed: ${err.message}`);
                        }
                      }}
                      className="p-2 rounded-xl bg-[#101A30] border border-[#24324B] text-[#94A3B8] hover:text-[#EF4444]"
                      title="Delete"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
