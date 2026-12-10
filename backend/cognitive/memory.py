"""
Memory Module
-------------
Scientific Motivation:
    Models multi-store human memory architecture: Sensory, Working (capacity-bounded
    7+/-2), Long-Term, Episodic (past scenarios/outcomes), and Semantic (domain facts
    and rules) with provenance tracking and forgetting policies.

Mathematical Model:
    Retrieval Score R_m = 0.50 * relevance(m, query) + 0.30 * recency_m + 0.20 * importance_m
    Working memory enforces capacity C (default 7), evicting lowest-importance items.

Assumptions & Limitations:
    - Lexical/tag overlap relevance is used as the deterministic baseline instead of
      external neural embeddings (vector search can be plugged in via adapter).
"""

from typing import Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry, MemoryResult


class MemoryModule:
    name = "memory"
    version = "1.0.0"

    def run(
        self,
        state: CognitiveState,
        memory_bank: List[MemoryEntry] | None = None,
        enabled: bool = True,
        working_capacity: int = 7,
    ) -> MemoryResult:
        if not enabled:
            result = MemoryResult(
                sensory_buffer=[],
                working_memory=[],
                retrieved_episodic=[],
                retrieved_semantic=[],
                retrieved_long_term=[],
                expired_count=0,
                working_memory_capacity=working_capacity,
                average_retrieval_score=0.0,
            )
            state.memory = result
            state.bump_version("memory")
            return result

        # 1. Sensory Memory: transient register of raw incoming stimuli before attentional filtering
        sensory_buffer: List[MemoryEntry] = [
            MemoryEntry(
                id=f"sens_{raw.id}",
                memory_type="sensory",
                title=raw.label,
                content={"source": raw.source, "value": raw.value, "category": raw.category},
                tags=[raw.category, raw.source],
                importance=round(raw.severity * 0.5 + raw.urgency * 0.5, 4),
                recency_score=1.0,
                relevance_score=0.5,
                retrieval_score=0.5,
                provenance=f"sensory:{raw.source}",
            )
            for raw in state.raw_observations
        ]

        selected_obs = (
            state.attention.selected_observations
            if state.attention
            else (state.perception.observations if state.perception else [])
        )

        # Build query tokens from selected observations and domain
        query_tokens: set[str] = {state.domain_id.lower()}
        for obs in selected_obs:
            query_tokens.update(obs.label.lower().split())
            query_tokens.add(obs.category.lower())
            query_tokens.update(e.lower() for e in obs.entities)

        # Populate working memory from current sensory/attended observations
        wm_entries: List[MemoryEntry] = []
        for obs in selected_obs[:working_capacity]:
            wm_entries.append(
                MemoryEntry(
                    id=f"wm_{obs.id}",
                    memory_type="working",
                    title=obs.label,
                    content={
                        "category": obs.category,
                        "severity": obs.normalized_severity,
                        "urgency": obs.normalized_urgency,
                        "entities": obs.entities,
                    },
                    tags=[obs.category, *obs.entities],
                    importance=round(0.6 * obs.normalized_severity + 0.4 * obs.normalized_urgency, 4),
                    recency_score=1.0,
                    relevance_score=1.0,
                    retrieval_score=1.0,
                    provenance=f"perception:{obs.id}",
                )
            )

        episodic: List[MemoryEntry] = []
        semantic: List[MemoryEntry] = []
        long_term: List[MemoryEntry] = []
        expired_count = 0

        for item in (memory_bank or []):
            if item.recency_score <= 0.05 and item.importance < 0.3:
                expired_count += 1
                continue

            item_tokens = {t.lower() for t in item.tags} | set(item.title.lower().split())
            overlap = len(query_tokens & item_tokens)
            relevance = min(1.0, overlap / max(min(len(query_tokens), 5), 1))
            retrieval_score = round(
                0.50 * relevance + 0.30 * item.recency_score + 0.20 * item.importance,
                4,
            )

            scored_entry = item.model_copy(
                update={
                    "relevance_score": round(relevance, 4),
                    "retrieval_score": retrieval_score,
                }
            )
            if item.memory_type == "episodic":
                episodic.append(scored_entry)
            elif item.memory_type == "semantic":
                semantic.append(scored_entry)
            elif item.memory_type == "long_term":
                long_term.append(scored_entry)

        episodic.sort(key=lambda m: (-m.retrieval_score, m.id))
        semantic.sort(key=lambda m: (-m.retrieval_score, m.id))
        long_term.sort(key=lambda m: (-m.retrieval_score, m.id))
        top_episodic = episodic[:5]
        top_semantic = semantic[:5]
        top_long_term = long_term[:5]

        all_retrieved = top_episodic + top_semantic + top_long_term
        avg_score = (
            round(sum(m.retrieval_score for m in all_retrieved) / len(all_retrieved), 4)
            if all_retrieved
            else 0.0
        )

        result = MemoryResult(
            sensory_buffer=sensory_buffer,
            working_memory=wm_entries,
            retrieved_episodic=top_episodic,
            retrieved_semantic=top_semantic,
            retrieved_long_term=top_long_term,
            expired_count=expired_count,
            working_memory_capacity=working_capacity,
            average_retrieval_score=avg_score,
        )
        state.memory = result
        state.bump_version("memory")
        return result
