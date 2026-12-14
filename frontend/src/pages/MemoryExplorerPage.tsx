import React, { useEffect, useState } from "react";
import { Database, Plus, Search, Trash2 } from "lucide-react";
import { api } from "../api/client";
import { useApp } from "../context/AppContext";

const MEM_BADGE: Record<string, string> = {
  sensory: "bg-[#22D3EE]/15 text-[#22D3EE] border-[#22D3EE]/30",
  working: "bg-[#3B82F6]/15 text-[#60A5FA] border-[#3B82F6]/30",
  episodic: "bg-[#8B5CF6]/15 text-[#C084FC] border-[#8B5CF6]/30",
  semantic: "bg-[#10B981]/15 text-[#10B981] border-[#10B981]/30",
  long_term: "bg-[#F59E0B]/15 text-[#F59E0B] border-[#F59E0B]/30",
};

export const MemoryExplorerPage: React.FC = () => {
  const { notify, t } = useApp();
  const [memories, setMemories] = useState<any[]>([]);
  const [filterType, setFilterType] = useState("");
  const [query, setQuery] = useState("");
  const [title, setTitle] = useState("");
  const [domainId, setDomainId] = useState("human_safety");
  const [tags, setTags] = useState("safety,protocol");

  const load = async () => {
    try {
      const data = await api.getMemories({
        memory_type: filterType || undefined,
        q: query || undefined,
      });
      setMemories(data);
    } catch (err: any) {
      notify("error", err.message);
    }
  };

  useEffect(() => {
    load();
  }, [filterType]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    try {
      await api.createMemory({
        domain_id: domainId,
        memory_type: "semantic",
        title,
        content: { note: "Researcher-curated semantic rule" },
        tags: tags.split(",").map((s) => s.trim()).filter(Boolean),
        importance: 0.85,
      });
      setTitle("");
      notify("success", "Semantic memory stored");
      load();
    } catch (err: any) {
      notify("error", err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-[#F1F5F9] flex items-center gap-2.5">
            <Database className="w-5 h-5 text-[#8B5CF6]" />
            {t("mem_title")}
          </h1>
          <p className="text-xs text-[#94A3B8] mt-1">{t("mem_subtitle")}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-[#64748B] absolute start-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && load()}
              placeholder={t("mem_searchPlaceholder")}
              className="mt-input ps-8 w-52"
            />
          </div>
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="mt-input w-auto"
          >
            <option value="">{t("mem_allTypes")}</option>
            <option value="sensory">{t("mem_sensory")}</option>
            <option value="working">{t("mem_working")}</option>
            <option value="episodic">{t("mem_episodic")}</option>
            <option value="semantic">{t("mem_semantic")}</option>
            <option value="long_term">{t("mem_longTerm")}</option>
          </select>
        </div>
      </div>

      <form onSubmit={handleAdd} className="mt-panel p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 items-end">
        <div className="lg:col-span-2">
          <label className="block text-[11px] text-[#94A3B8] mb-1.5">{t("mem_addLabel")}</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder={t("mem_addPlaceholder")}
            className="mt-input"
          />
        </div>
        <div>
          <label className="block text-[11px] text-[#94A3B8] mb-1.5">{t("mem_domain")}</label>
          <input
            type="text"
            value={domainId}
            onChange={(e) => setDomainId(e.target.value)}
            className="mt-input"
          />
        </div>
        <div>
          <label className="block text-[11px] text-[#94A3B8] mb-1.5">{t("mem_tags")}</label>
          <input
            type="text"
            value={tags}
            onChange={(e) => setTags(e.target.value)}
            className="mt-input"
          />
        </div>
        <button type="submit" className="mt-btn-primary h-[34px]">
          <Plus className="w-3.5 h-3.5" /> {t("mem_storeBtn")}
        </button>
      </form>

      {memories.length === 0 ? (
        <div className="mt-panel p-10 text-center text-xs text-[#94A3B8]">
          <Database className="w-7 h-7 text-[#8B5CF6] mx-auto mb-2" />
          {t("mem_empty")}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {memories.map((m) => (
            <div key={m.id} className="mt-panel p-4 flex flex-col justify-between gap-3">
              <div className="space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <span
                    className={`px-2 py-0.5 rounded-md text-[10px] font-semibold uppercase border ${
                      MEM_BADGE[m.memory_type] || "bg-[#8B5CF6]/15 text-[#C084FC] border-[#8B5CF6]/30"
                    }`}
                  >
                    {m.memory_type}
                  </span>
                  <button
                    onClick={async () => {
                      await api.deleteMemory(m.id);
                      notify("info", "Memory record removed");
                      load();
                    }}
                    className="text-[#64748B] hover:text-[#EF4444] transition-colors"
                    title="Delete memory"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
                <div className="text-xs font-semibold text-[#F1F5F9] leading-snug">{m.title}</div>
                <div className="text-[11px] text-[#94A3B8]">
                  Domain: {m.domain_id} • Provenance: {m.provenance}
                </div>
              </div>
              <div className="flex items-center justify-between text-[11px] pt-2 border-t border-[#24324B] tabular-nums">
                <span className="text-[#22D3EE] font-medium">Score: {m.retrieval_score}</span>
                <span className="text-[#94A3B8]">Importance: {m.importance}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
