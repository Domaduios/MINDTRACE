import React, { useEffect, useMemo, useState } from "react";
import { Background, Controls, Edge, Node, ReactFlow } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { Brain, RefreshCw, Sparkles } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

export const CognitiveStudioPage: React.FC = () => {
  const { activeSimulationId, setActiveSimulationId, notify, t } = useApp();
  const [runs, setRuns] = useState<any[]>([]);
  const [selectedRunId, setSelectedRunId] = useState<string>(activeSimulationId || "");
  const [simDetail, setSimDetail] = useState<any>(null);
  const [events, setEvents] = useState<any[]>([]);
  const [snapshots, setSnapshots] = useState<any[]>([]);
  const [selectedStageIdx, setSelectedStageIdx] = useState<number>(0);
  const [xaiExplanation, setXaiExplanation] = useState<any>(null);
  const [explaining, setExplaining] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadRuns = async () => {
    setLoading(true);
    try {
      const list = await api.getSimulations(25);
      setRuns(list);
      const targetId =
        selectedRunId && list.some((r) => r.id === selectedRunId)
          ? selectedRunId
          : list[0]?.id || "";
      setSelectedRunId(targetId);
      if (targetId) {
        setActiveSimulationId(targetId);
        await loadSimulationTrace(targetId);
      }
    } catch (err: any) {
      notify("error", err.message);
    } finally {
      setLoading(false);
    }
  };

  const loadSimulationTrace = async (simId: string) => {
    setXaiExplanation(null);
    const [detail, evs, snaps] = await Promise.all([
      api.getSimulation(simId),
      api.getSimulationEvents(simId),
      api.getSimulationSnapshots(simId),
    ]);
    setSimDetail(detail);
    setEvents(evs);
    setSnapshots(snaps);
    setSelectedStageIdx(0);
  };

  useEffect(() => {
    loadRuns();
  }, []);

  const handleSelectRun = async (id: string) => {
    setSelectedRunId(id);
    setActiveSimulationId(id);
    await loadSimulationTrace(id);
  };

  const handleReplay = async () => {
    if (!selectedRunId) return;
    try {
      const replayed = await api.replaySimulation(selectedRunId);
      notify("success", `Replayed deterministically (seed ${replayed.random_seed})`);
      await loadRuns();
      await handleSelectRun(replayed.id);
    } catch (err: any) {
      notify("error", err.message);
    }
  };

  const handleExplain = async () => {
    if (!selectedRunId) return;
    setExplaining(true);
    try {
      const res = await api.explainSimulation(selectedRunId);
      setXaiExplanation(res);
    } catch (err: any) {
      notify("error", err.message);
    } finally {
      setExplaining(false);
    }
  };

  const { nodes, edges } = useMemo(() => {
    const n: Node[] = events.map((ev, idx) => {
      const isSelected = idx === selectedStageIdx;
      return {
        id: String(ev.sequence),
        position: { x: (idx % 4) * 235, y: Math.floor(idx / 4) * 115 },
        data: {
          label: (
            <div className="text-start">
              <div className="text-[10px] text-[#22D3EE] font-mono">Stage {ev.sequence}</div>
              <div className="text-xs font-semibold text-[#F1F5F9]">{ev.stage}</div>
              <div className="text-[10px] text-[#94A3B8]">
                {ev.actor} • {ev.duration_ms}ms
              </div>
            </div>
          ),
        },
        style: {
          background: isSelected ? "#15213A" : "#0B1224",
          border: isSelected ? "1.5px solid #22D3EE" : "1px solid #24324B",
          borderRadius: 12,
          padding: 10,
          width: 205,
          color: "#F1F5F9",
          boxShadow: isSelected ? "0 0 18px rgba(34,211,238,0.18)" : "none",
        },
      };
    });

    const e: Edge[] = events.slice(0, -1).map((ev, idx) => ({
      id: `e-${ev.sequence}-${events[idx + 1].sequence}`,
      source: String(ev.sequence),
      target: String(events[idx + 1].sequence),
      animated: true,
      style: { stroke: "#3B82F6", strokeWidth: 1.5 },
    }));
    return { nodes: n, edges: e };
  }, [events, selectedStageIdx]);

  const activeEvent = events[selectedStageIdx];
  const activeSnapshot = snapshots[selectedStageIdx];
  const finalState = simDetail?.final_state;

  if (loading) {
    return <div className="text-sm text-[#94A3B8] py-12 text-center">{t("loading")}</div>;
  }

  if (!runs.length) {
    return (
      <div className="mt-panel p-10 text-center space-y-3">
        <Brain className="w-9 h-9 text-[#22D3EE] mx-auto" />
        <h2 className="text-base font-semibold">{t("studio_emptyTitle")}</h2>
        <p className="text-xs text-[#94A3B8] max-w-md mx-auto">{t("studio_emptyDesc")}</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
            <Brain className="w-5 h-5 text-[#22D3EE]" />
            {t("studio_title")}
          </h1>
          <p className="text-xs text-[#94A3B8] mt-1">{t("studio_subtitle")}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <select
            value={selectedRunId}
            onChange={(e) => handleSelectRun(e.target.value)}
            className="mt-input w-auto min-w-[230px]"
          >
            {runs.map((r) => (
              <option key={r.id} value={r.id}>
                {r.domain_id} • {r.id.slice(0, 8)} ({Math.round(r.confidence * 100)}% conf)
              </option>
            ))}
          </select>
          <button onClick={handleReplay} className="mt-btn-secondary text-[#22D3EE]">
            <RefreshCw className="w-3.5 h-3.5" /> {t("studio_replay")}
          </button>
          <button onClick={handleExplain} disabled={explaining} className="mt-btn-primary">
            <Sparkles className="w-3.5 h-3.5" />
            {explaining ? "..." : "Explain (XAI)"}
          </button>
        </div>
      </div>

      {/* Interactive Cognitive Graph */}
      <div className="mt-panel p-3 h-[350px]">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodeClick={(_, node) => {
            const idx = events.findIndex((ev) => String(ev.sequence) === node.id);
            if (idx >= 0) setSelectedStageIdx(idx);
          }}
          fitView
        >
          <Background color="#24324B" gap={20} />
          <Controls />
        </ReactFlow>
      </div>

      {xaiExplanation && (
        <div className="mt-panel-elevated p-5 space-y-2 border-[#22D3EE]/30">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-xs font-semibold text-[#22D3EE]">
              <Sparkles className="w-4 h-4" />
              Explainable AI (XAI) Narrative Summary
            </div>
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-[#070B18] border border-[#24324B] text-[#94A3B8]">
              {xaiExplanation.provider || "deterministic"}
            </span>
          </div>
          <p className="text-xs text-[#F1F5F9] leading-relaxed whitespace-pre-line">
            {xaiExplanation.summary || xaiExplanation.explanation || xaiExplanation.narrative || JSON.stringify(xaiExplanation)}
          </p>
        </div>
      )}

      {/* Stage Inspector + Metacognition */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="mt-panel p-5 lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-[#F1F5F9]">
              {t("studio_stageInspector")}: {activeEvent?.stage || "—"}
            </h2>
            <span className="text-xs font-mono text-[#22D3EE]">
              {activeEvent?.actor} • {activeEvent?.duration_ms} ms
            </span>
          </div>

          <div className="flex gap-1.5 flex-wrap">
            {events.map((ev, idx) => (
              <button
                key={ev.id}
                onClick={() => setSelectedStageIdx(idx)}
                className={`px-2.5 py-1.5 rounded-lg text-[11px] font-medium border transition-colors ${
                  idx === selectedStageIdx
                    ? "bg-[#3B82F6]/20 border-[#22D3EE] text-[#22D3EE]"
                    : "bg-[#070B18] border-[#24324B] text-[#94A3B8] hover:text-[#F1F5F9]"
                }`}
              >
                {ev.sequence}. {ev.stage}
              </button>
            ))}
          </div>

          <div className="p-3.5 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
            <div className="text-[11px] font-semibold text-[#94A3B8] mb-2">{t("studio_outputPayload")}</div>
            <pre className="text-xs text-[#F1F5F9] overflow-x-auto max-h-64 font-mono">
              {JSON.stringify(activeEvent?.payload || {}, null, 2)}
            </pre>
          </div>

          {activeSnapshot && (
            <div className="p-3.5 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
              <div className="text-[11px] font-semibold text-[#94A3B8] mb-2">
                {t("studio_snapshot")} (v{activeSnapshot.version})
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="p-2 rounded-lg bg-[#101A30] border border-[#24324B]">
                  <span className="text-[#94A3B8] block text-[10px]">Ambiguity</span>
                  <span className="font-mono font-semibold">{activeSnapshot.state_data?.perception?.ambiguity_score ?? "—"}</span>
                </div>
                <div className="p-2 rounded-lg bg-[#101A30] border border-[#24324B]">
                  <span className="text-[#94A3B8] block text-[10px]">Attended</span>
                  <span className="font-mono font-semibold">{activeSnapshot.state_data?.attention?.capacity_used ?? "—"}</span>
                </div>
                <div className="p-2 rounded-lg bg-[#101A30] border border-[#24324B]">
                  <span className="text-[#94A3B8] block text-[10px]">Arousal</span>
                  <span className="font-mono font-semibold">{activeSnapshot.state_data?.affective_state?.arousal ?? "—"}</span>
                </div>
                <div className="p-2 rounded-lg bg-[#101A30] border border-[#24324B]">
                  <span className="text-[#94A3B8] block text-[10px]">Conflicts</span>
                  <span className="font-mono font-semibold">{activeSnapshot.state_data?.conflicts?.length ?? 0}</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Metacognition & Calibration */}
        <div className="mt-panel p-5 space-y-4">
          <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("studio_metaTitle")}</h2>
          {finalState?.metacognition && (
            <div className="space-y-3 text-xs">
              <div className="flex justify-between p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
                <span className="text-[#94A3B8]">{t("studio_calibratedConf")}</span>
                <span className="font-bold text-[#10B981] tabular-nums">
                  {(finalState.metacognition.calibrated_confidence * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
                <span className="text-[#94A3B8]">{t("studio_epistemicUnc")}</span>
                <span className="font-bold text-[#F59E0B] tabular-nums">
                  {(finalState.metacognition.epistemic_uncertainty * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
                <span className="text-[#94A3B8]">{t("studio_evidenceComp")}</span>
                <span className="font-mono font-semibold tabular-nums">
                  {(finalState.metacognition.evidence_completeness * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
                <span className="text-[#94A3B8]">{t("studio_consistency")}</span>
                <span className="font-mono font-semibold tabular-nums">
                  {(finalState.metacognition.consistency_score * 100).toFixed(1)}%
                </span>
              </div>
              {finalState.metacognition.detected_biases_or_errors?.length > 0 && (
                <div className="p-3 rounded-xl bg-[#F59E0B]/10 border border-[#F59E0B]/30 text-[#F59E0B]">
                  <div className="font-semibold mb-1">{t("studio_flags")}</div>
                  <ul className="list-disc ps-4 space-y-0.5">
                    {finalState.metacognition.detected_biases_or_errors.map((f: string, i: number) => (
                      <li key={i}>{f}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
