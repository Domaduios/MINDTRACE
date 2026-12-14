import React, { useEffect, useMemo, useState } from "react";
import { Background, Controls, Edge, Node, ReactFlow } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { AlertTriangle, MessageSquare, Network } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

const AGENT_COLORS: Record<string, string> = {
  sensory: "#22D3EE",
  filter: "#3B82F6",
  memory: "#8B5CF6",
  reasoning: "#C084FC",
  planning: "#10B981",
  simulation: "#06B6D4",
  decision: "#3B82F6",
  critic: "#F59E0B",
  learning: "#10B981",
  coordinator: "#EC4899",
};

export const AgentNetworkPage: React.FC = () => {
  const { activeSimulationId, notify, t } = useApp();
  const [agents, setAgents] = useState<any[]>([]);
  const [messages, setMessages] = useState<any[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<any>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const [agList, msgList] = await Promise.all([
          api.getAgents(),
          activeSimulationId
            ? api.getSimulationMessages(activeSimulationId)
            : api.getRecentMessages(30),
        ]);
        setAgents(agList);
        setMessages(msgList);
        if (agList.length) setSelectedAgent(agList[0]);
      } catch (err: any) {
        notify("error", err.message);
      }
    };
    load();
  }, [activeSimulationId]);

  const { nodes, edges } = useMemo(() => {
    const positions: Record<string, { x: number; y: number }> = {
      perception_agent: { x: 40, y: 140 },
      attention_agent: { x: 250, y: 60 },
      memory_agent: { x: 250, y: 220 },
      reasoning_agent: { x: 460, y: 140 },
      planning_agent: { x: 670, y: 60 },
      simulation_agent: { x: 670, y: 220 },
      decision_agent: { x: 880, y: 140 },
      critic_agent: { x: 880, y: 280 },
      learning_agent: { x: 460, y: 300 },
      coordinator_agent: { x: 460, y: 0 },
    };

    const n: Node[] = agents.map((ag) => {
      const color = AGENT_COLORS[ag.agent_type] || "#3B82F6";
      const isSelected = selectedAgent?.id === ag.id;
      return {
        id: ag.id,
        position: positions[ag.id] || { x: 100, y: 100 },
        data: {
          label: (
            <div className="text-start">
              <div className="text-[10px] uppercase tracking-wider font-semibold" style={{ color }}>
                {ag.agent_type}
              </div>
              <div className="text-xs font-bold text-[#F1F5F9]">{ag.name}</div>
              <div className="text-[10px] text-[#94A3B8] tabular-nums">Runs: {ag.executions_count}</div>
            </div>
          ),
        },
        style: {
          background: isSelected ? "#15213A" : "#0B1224",
          border: `1.5px solid ${color}`,
          borderRadius: 12,
          padding: 10,
          width: 185,
          boxShadow: isSelected ? `0 0 18px ${color}33` : "none",
        },
      };
    });

    const links: [string, string][] = [
      ["perception_agent", "attention_agent"],
      ["attention_agent", "memory_agent"],
      ["memory_agent", "reasoning_agent"],
      ["reasoning_agent", "planning_agent"],
      ["planning_agent", "simulation_agent"],
      ["simulation_agent", "decision_agent"],
      ["decision_agent", "critic_agent"],
      ["critic_agent", "coordinator_agent"],
      ["coordinator_agent", "learning_agent"],
    ];

    const e: Edge[] = links.map(([s, t]) => ({
      id: `${s}-${t}`,
      source: s,
      target: t,
      animated: true,
      style: { stroke: "#3B82F6", strokeWidth: 1.5 },
    }));

    return { nodes: n, edges: e };
  }, [agents, selectedAgent]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
          <Network className="w-5 h-5 text-[#22D3EE]" />
          {t("agents_title")}
        </h1>
        <p className="text-xs text-[#94A3B8] mt-1">{t("agents_subtitle")}</p>
      </div>

      <div className="mt-panel p-3 h-[390px]">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodeClick={(_, node) => {
            const ag = agents.find((a) => a.id === node.id);
            if (ag) setSelectedAgent(ag);
          }}
          fitView
        >
          <Background color="#24324B" gap={20} />
          <Controls />
        </ReactFlow>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="mt-panel p-5 space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-[#F1F5F9]">
            <Network className="w-4 h-4 text-[#22D3EE]" />
            {t("agents_spec")}
          </div>
          {selectedAgent ? (
            <div className="space-y-3 text-xs">
              <div>
                <div className="text-base font-bold text-[#F1F5F9]">{selectedAgent.name}</div>
                <div className="text-[#22D3EE] font-medium mt-0.5">{selectedAgent.role}</div>
              </div>
              <p className="text-[#94A3B8] leading-relaxed">{selectedAgent.description}</p>
              <div className="grid grid-cols-2 gap-2.5">
                <div className="p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
                  <div className="text-[#94A3B8] text-[10px]">Version</div>
                  <div className="font-mono font-semibold mt-0.5">v{selectedAgent.version}</div>
                </div>
                <div className="p-3 rounded-xl bg-[#070B18]/80 border border-[#24324B]">
                  <div className="text-[#94A3B8] text-[10px]">Executions</div>
                  <div className="font-mono font-semibold mt-0.5 tabular-nums">{selectedAgent.executions_count}</div>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-xs text-[#94A3B8]">{t("agents_clickHint")}</div>
          )}
        </div>

        <div className="mt-panel p-5 lg:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm font-semibold text-[#F1F5F9]">
              <MessageSquare className="w-4 h-4 text-[#8B5CF6]" />
              {t("agents_messagesTitle")} ({messages.length})
            </div>
          </div>
          {messages.length === 0 ? (
            <div className="text-xs text-[#94A3B8] py-10 text-center">{t("agents_noMessages")}</div>
          ) : (
            <div className="space-y-2.5 max-h-72 overflow-y-auto pe-1">
              {messages.map((m) => (
                <div
                  key={m.id}
                  className="p-3.5 rounded-xl bg-[#070B18]/80 border border-[#24324B] flex items-start justify-between gap-3 text-xs"
                >
                  <div className="space-y-1.5 min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-semibold text-[#22D3EE]">{m.sender}</span>
                      <span className="text-[#64748B]">→</span>
                      <span className="font-semibold text-[#C084FC]">{m.recipient}</span>
                      <span
                        className={`px-2 py-0.5 rounded-md text-[10px] font-semibold ${
                          m.message_type === "Conflict"
                            ? "bg-[#EF4444]/15 text-[#EF4444] border border-[#EF4444]/30"
                            : m.message_type === "Critique"
                            ? "bg-[#F59E0B]/15 text-[#F59E0B] border border-[#F59E0B]/30"
                            : "bg-[#3B82F6]/15 text-[#3B82F6] border border-[#3B82F6]/30"
                        }`}
                      >
                        {m.message_type}
                      </span>
                    </div>
                    <div className="text-[11px] text-[#94A3B8] font-mono break-all">
                      {JSON.stringify(m.payload)}
                    </div>
                  </div>
                  {m.message_type === "Conflict" && (
                    <AlertTriangle className="w-4 h-4 text-[#EF4444] shrink-0" />
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
