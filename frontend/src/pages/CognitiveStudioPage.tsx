import React, { useEffect, useMemo, useState } from "react";
import {
  Background,
  Controls,
  Edge,
  Node,
  ReactFlow,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { Brain, Play, RefreshCw } from "lucide-react";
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
  const [loading, setLoading] = useState(true);

  const loadRuns = async () => {
    setLoading(true);
    try {
      const list = await api.getSimulations(25);
      setRuns(list);
      const targetId = selectedRunId && list.some((r) => r.id === selectedRunId)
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

  const { nodes, edges } = useMemo(() => {
    const n: Node[] = events.map((ev, idx) => {
      const isSelected = idx === selectedStageIdx;
      return {
        id: String(ev.sequence),
        position: { x: (idx % 4) * 230, y: Math.floor(idx / 4) * 115 },
        data: {
          label: (
            <div className="text-left">
              <div className="text-[10px] text-[#22D3EE] font-mono">Stage {ev.sequence}</div>
              <div className="text-xs font-semibold text-[#F1F5F9]">{ev.stage}</div>
              <div className="text-[10px] text-[#94A3B8]">{ev.actor} • {ev.duration_ms}ms</div>
            </div>
          ),
        },
        style: {
          background: isSelected ? "#15213A" : "#101A30",
          border: isSelected ? "1.5px solid #22D3EE" : "1px solid #24324B",
          borderRadius: 10,
          padding: 10,
          width: 195,
          color: "#F1F5F9",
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
    return <div className="text-sm text-[#94A3B8]">Loading Cognitive Studio...</div>;
  }

  if (!runs.length) {
    return (
      <div className="mt-panel p-8 text-center space-y-3">
        <Brain className="w-8 h-8 text-[#22D3EE] mx-auto" />
        <h2 className="text-base font-semibold">{t("studio_emptyTitle")}</h2>
        <p className="text-xs text-[#94A3B8]">
          {t("studio_emptyDesc")}
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-[#F1F5F9]">{t("studio_title")}</h1>
          <p className="text-xs text-[#94A3B8]">
            {t("studio_subtitle")}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={selectedRunId}
            onChange={(e) => handleSelectRun(e.target.value)}
            className="bg-[#101A30] border border-[#24324B] rounded-lg px-3 py-1.5 text-xs text-[#F1F5F9]"
          >
            {runs.map((r) => (
              <option key={r.id} value={r.id}>
                {r.domain_id} • {r.id.slice(0, 8)} ({Math.round(r.confidence * 100)}% conf)
              </option>
            ))}
          </select>
          <button
            onClick={handleReplay}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#15213A] border border-[#24324B] text-xs text-[#22D3EE] hover:bg-[#1E2E4E]"
          >
            <RefreshCw className="w-3.5 h-3.5" /> {t("studio_replay")}
          </button>
        </div>
      </div>

      {/* Interactive Cognitive Graph */}
      <div className="mt-panel p-3 h-[340px]">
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

      {/* Stage Inspector + Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="mt-panel p-5 lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-[#F1F5F9]">
              {t("studio_stageInspector")}: {activeEvent?.stage || "—"}
            </h2>
            <span className="text-xs text-[#22D3EE]">
              {activeEvent?.actor} • {activeEvent?.duration_ms} ms
            </span>
          </div>

          <div className="flex gap-1.5 flex-wrap">
            {events.map((ev, idx) => (
              <button
                key={ev.id}
                onClick={() => setSelectedStageIdx(idx)}
                className={`px-2.5 py-1 rounded text-[11px] font-medium border ${
                  idx === selectedStageIdx
                    ? "bg-[#3B82F6]/20 border-[#22D3EE] text-[#22D3EE]"
                    : "bg-[#0B1224] border-[#24324B] text-[#94A3B8]"
                }`}
              >
                {ev.sequence}. {ev.stage}
              </button>
            ))}
          </div>

          <div className="p-3 rounded-lg bg-[#0B1224] border border-[#24324B]">
            <div className="text-[11px] font-semibold text-[#94A3B8] mb-1.5">{t("studio_outputPayload")}</div>
            <pre className="text-xs text-[#F1F5F9] overflow-x-auto max-h-60">
              {JSON.stringify(activeEvent?.payload || {}, null, 2)}
            </pre>
          </div>

          {activeSnapshot && (
            <div className="p-3 rounded-lg bg-[#0B1224] border border-[#24324B]">
              <div className="text-[11px] font-semibold text-[#94A3B8] mb-1.5">
                {t("studio_snapshot")} (v{activeSnapshot.version})
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                <div>
                  <span className="text-[#94A3B8]">Ambiguity:</span>{" "}
                  <span className="font-mono">{activeSnapshot.state_data?.perception?.ambiguity_score ?? "—"}</span>
                </div>
                <div>
                  <span className="text-[#94A3B8]">Attended:</span>{" "}
                  <span className="font-mono">{activeSnapshot.state_data?.attention?.capacity_used ?? "—"}</span>
                </div>
                <div>
                  <span className="text-[#94A3B8]">Arousal:</span>{" "}
                  <span className="font-mono">{activeSnapshot.state_data?.affective_state?.arousal ?? "—"}</span>
                </div>
                <div>
                  <span className="text-[#94A3B8]">Conflicts:</span>{" "}
                  <span className="font-mono">{activeSnapshot.state_data?.conflicts?.length ?? 0}</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Metacognition & Final Decision Card */}
        <div className="mt-panel p-5 space-y-4">
          <h2 className="text-sm font-semibold text-[#F1F5F9]">{t("studio_metaTitle")}</h2>
          {finalState?.metacognition && (
            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between p-2 rounded bg-[#0B1224]">
                <span className="text-[#94A3B8]">{t("studio_calibratedConf")}</span>
                <span className="font-bold text-[#10B981]">
                  {(finalState.metacognition.calibrated_confidence * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between p-2 rounded bg-[#0B1224]">
                <span className="text-[#94A3B8]">{t("studio_epistemicUnc")}</span>
                <span className="font-bold text-[#F59E0B]">
                  {(finalState.metacognition.epistemic_uncertainty * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between p-2 rounded bg-[#0B1224]">
                <span className="text-[#94A3B8]">{t("studio_evidenceComp")}</span>
                <span className="font-mono">
                  {(finalState.metacognition.evidence_completeness * 100).toFixed(1)}%
                </span>
              </div>
              <div className="flex justify-between p-2 rounded bg-[#0B1224]">
                <span className="text-[#94A3B8]">{t("studio_consistency")}</span>
                <span className="font-mono">
                  {(finalState.metacognition.consistency_score * 100).toFixed(1)}%
                </span>
              </div>
              {finalState.metacognition.detected_biases_or_errors?.length > 0 && (
                <div className="p-2.5 rounded bg-[#F59E0B]/10 border border-[#F59E0B]/30 text-[#F59E0B]">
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
