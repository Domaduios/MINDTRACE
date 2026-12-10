import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { CheckCircle, Copy, Play, Plus, Trash2 } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const ScenarioBuilderPage: React.FC = () => {
  const { setActiveSimulationId, notify, searchQuery, t } = useApp();
  const navigate = useNavigate();

  const [domains, setDomains] = useState<any[]>([]);
  const [scenarios, setScenarios] = useState<any[]>([]);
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
  const [runningId, setRunningId] = useState<string | null>(null);

  const loadAll = async () => {
    try {
      const [d, s] = await Promise.all([api.getDomains(), api.getScenarios()]);
      setDomains(d);
      setScenarios(s);
    } catch (err: any) {
      notify("error", err.message);
    }
  };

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
    const res = await api.validateScenario(buildPayload());
    if (res.valid) {
      setValidationMsg("Valid scenario configuration.");
      notify("success", "Scenario validated successfully.");
    } else {
      setValidationMsg(res.errors.join("; "));
      notify("error", res.errors.join("; "));
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createScenario(buildPayload());
      notify("success", "Scenario saved.");
      setName("");
      await loadAll();
    } catch (err: any) {
      notify("error", err.message);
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
      notify("error", err.message);
    } finally {
      setRunningId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-[#F1F5F9]">{t("sc_title")}</h1>
          <p className="text-xs text-[#94A3B8]">
            {t("sc_subtitle")}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Form */}
        <form onSubmit={handleCreate} className="mt-panel p-5 lg:col-span-2 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-[#94A3B8] mb-1">{t("sc_domain")}</label>
              <select
                value={selectedDomain}
                onChange={(e) => setSelectedDomain(e.target.value)}
                className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-2 text-sm text-[#F1F5F9]"
              >
                {domains.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-[#94A3B8] mb-1">{t("sc_name")}</label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder={t("sc_namePlaceholder")}
                className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-2 text-sm text-[#F1F5F9]"
              />
            </div>
          </div>

          {activeDomainObj?.templates?.length > 0 && (
            <div>
              <div className="text-xs font-medium text-[#94A3B8] mb-1.5">{t("sc_loadTemplate")}</div>
              <div className="flex flex-wrap gap-2">
                {activeDomainObj.templates.map((tpl: any) => (
                  <button
                    key={tpl.id}
                    type="button"
                    onClick={() => applyTemplate(tpl)}
                    className="px-3 py-1.5 rounded-lg bg-[#15213A] hover:bg-[#1E2E4E] border border-[#24324B] text-xs text-[#22D3EE]"
                  >
                    {tpl.name}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-medium text-[#94A3B8] mb-1">{t("sc_description")}</label>
            <textarea
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder={t("sc_descPlaceholder")}
              className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-2 text-sm text-[#F1F5F9]"
            />
          </div>

          <div className="p-4 rounded-lg bg-[#0B1224] border border-[#24324B] space-y-3">
            <div className="text-xs font-semibold text-[#F1F5F9]">{t("sc_primaryObs")}</div>
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
              <div className="sm:col-span-2">
                <label className="block text-[11px] text-[#94A3B8] mb-1">{t("sc_label")}</label>
                <input
                  type="text"
                  value={obsLabel}
                  onChange={(e) => setObsLabel(e.target.value)}
                  className="w-full bg-[#101A30] border border-[#24324B] rounded px-2.5 py-1.5 text-xs"
                />
              </div>
              <div>
                <label className="block text-[11px] text-[#94A3B8] mb-1">{t("sc_severity")} ({obsSeverity})</label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={obsSeverity}
                  onChange={(e) => setObsSeverity(parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>
              <div>
                <label className="block text-[11px] text-[#94A3B8] mb-1">{t("sc_urgency")} ({obsUrgency})</label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={obsUrgency}
                  onChange={(e) => setObsUrgency(parseFloat(e.target.value))}
                  className="w-full"
                />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div>
              <label className="block text-xs text-[#94A3B8] mb-1">{t("sc_budget")}</label>
              <input
                type="number"
                step="0.05"
                min="0.1"
                max="5"
                value={budget}
                onChange={(e) => setBudget(parseFloat(e.target.value))}
                className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-1.5 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-[#94A3B8] mb-1">{t("sc_maxRisk")}</label>
              <input
                type="number"
                step="0.05"
                min="0.1"
                max="1"
                value={maxRisk}
                onChange={(e) => setMaxRisk(parseFloat(e.target.value))}
                className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-1.5 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-[#94A3B8] mb-1">{t("sc_attentionCap")}</label>
              <input
                type="number"
                min="1"
                max="10"
                value={attentionCap}
                onChange={(e) => setAttentionCap(parseInt(e.target.value, 10))}
                className="w-full bg-[#0B1224] border border-[#24324B] rounded-lg px-3 py-1.5 text-sm"
              />
            </div>
            <div className="flex items-end pb-1.5">
              <label className="inline-flex items-center gap-2 text-xs text-[#F1F5F9] cursor-pointer">
                <input
                  type="checkbox"
                  checked={affectiveEnabled}
                  onChange={(e) => setAffectiveEnabled(e.target.checked)}
                />
                {t("sc_affective")}
              </label>
            </div>
          </div>

          {validationMsg && (
            <div className="text-xs px-3 py-2 rounded bg-[#10B981]/10 border border-[#10B981]/30 text-[#10B981]">
              {validationMsg}
            </div>
          )}

          <div className="flex items-center gap-3 pt-2">
            <button
              type="button"
              onClick={handleValidate}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#15213A] border border-[#24324B] text-xs font-medium hover:bg-[#1E2E4E]"
            >
              <CheckCircle className="w-4 h-4 text-[#10B981]" /> {t("sc_validate")}
            </button>
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white text-xs font-medium"
            >
              <Plus className="w-4 h-4" /> {t("sc_save")}
            </button>
          </div>
        </form>

        {/* Saved Scenarios List */}
        <div className="mt-panel p-5 space-y-3">
          <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("sc_savedList")} ({scenarios.length})</h2>
          <div className="space-y-2.5 max-h-[540px] overflow-y-auto pe-1">
            {scenarios
              .filter(
                (sc) =>
                  !searchQuery ||
                  sc.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                  sc.domain_id.toLowerCase().includes(searchQuery.toLowerCase())
              )
              .map((sc) => (
              <div key={sc.id} className="p-3 rounded-lg bg-[#0B1224] border border-[#24324B] space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="text-xs font-semibold text-[#F1F5F9]">{sc.name}</div>
                    <div className="text-[11px] text-[#94A3B8]">
                      {sc.domain_id} {sc.is_demo && "• Demo"}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleRun(sc.id)}
                    disabled={runningId === sc.id}
                    className="flex-1 inline-flex items-center justify-center gap-1.5 px-2.5 py-1.5 rounded bg-[#3B82F6] hover:bg-[#2563EB] text-white text-xs font-medium"
                  >
                    <Play className="w-3.5 h-3.5" />
                    {runningId === sc.id ? "Running..." : "Run"}
                  </button>
                  <button
                    onClick={async () => {
                      await api.duplicateScenario(sc.id);
                      notify("success", "Scenario duplicated");
                      loadAll();
                    }}
                    className="p-1.5 rounded bg-[#15213A] border border-[#24324B] text-[#94A3B8] hover:text-[#F1F5F9]"
                    title="Duplicate"
                  >
                    <Copy className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={async () => {
                      await api.deleteScenario(sc.id);
                      notify("info", "Scenario deleted");
                      loadAll();
                    }}
                    className="p-1.5 rounded bg-[#15213A] border border-[#24324B] text-[#94A3B8] hover:text-[#EF4444]"
                    title="Delete"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
