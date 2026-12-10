"""
Perception Module
-----------------
Scientific Motivation:
    Models early cognitive feature extraction, sensory normalization, entity/event
    recognition, and ambiguity detection from structured scenario inputs.

Mathematical Model:
    - Severity and urgency are clamped and normalized to [0, 1].
    - Ambiguity score: A = (missing_attribute_ratio * 0.6) + ((1 - mean_reliability) * 0.4).
    - Global feature vector aggregates mean severity, mean urgency, max severity,
      and observation density.

Assumptions & Limitations:
    - Assumes structured observation records rather than raw unstructured pixels/audio.
    - Reliability is provided or defaulted rather than learned from sensor hardware.
"""

from typing import Dict, List
from backend.cognitive.state import (
    CognitiveState,
    PerceptionResult,
    StructuredObservation,
)


class PerceptionModule:
    name = "perception"
    version = "1.0.0"

    def run(self, state: CognitiveState) -> PerceptionResult:
        structured: List[StructuredObservation] = []
        all_entities: set[str] = set()
        missing_fields: List[str] = []
        reliabilities: List[float] = []
        severities: List[float] = []
        urgencies: List[float] = []

        for raw in state.raw_observations:
            ambiguities: List[str] = []
            if raw.value is None:
                ambiguities.append(f"Missing primary value for '{raw.label}'")
                missing_fields.append(f"{raw.id}.value")
            if raw.reliability < 0.6:
                ambiguities.append(f"Low source reliability ({raw.reliability:.2f})")

            entities = [raw.source, raw.category]
            if "entity" in raw.attributes:
                entities.append(str(raw.attributes["entity"]))
            if "location" in raw.attributes:
                entities.append(str(raw.attributes["location"]))
            unique_entities = sorted(set(e for e in entities if e))
            all_entities.update(unique_entities)

            norm_sev = max(0.0, min(1.0, float(raw.severity)))
            norm_urg = max(0.0, min(1.0, float(raw.urgency)))
            rel = max(0.0, min(1.0, float(raw.reliability)))

            features: Dict[str, float] = {
                "severity": round(norm_sev, 4),
                "urgency": round(norm_urg, 4),
                "reliability": round(rel, 4),
                "composite_signal": round(0.5 * norm_sev + 0.35 * norm_urg + 0.15 * rel, 4),
            }

            structured.append(
                StructuredObservation(
                    id=raw.id,
                    label=raw.label,
                    category=raw.category,
                    normalized_severity=round(norm_sev, 4),
                    normalized_urgency=round(norm_urg, 4),
                    reliability=round(rel, 4),
                    features=features,
                    entities=unique_entities,
                    ambiguities=ambiguities,
                )
            )
            reliabilities.append(rel)
            severities.append(norm_sev)
            urgencies.append(norm_urg)

        n = len(structured)
        mean_rel = sum(reliabilities) / n if n else 0.0
        mean_sev = sum(severities) / n if n else 0.0
        mean_urg = sum(urgencies) / n if n else 0.0
        max_sev = max(severities) if n else 0.0
        missing_ratio = len(missing_fields) / max(n, 1)
        ambiguity_score = round(min(1.0, missing_ratio * 0.6 + (1.0 - mean_rel) * 0.4), 4)

        result = PerceptionResult(
            observations=structured,
            entities=sorted(all_entities),
            missing_fields=missing_fields,
            ambiguity_score=ambiguity_score,
            feature_vector={
                "observation_count": float(n),
                "mean_severity": round(mean_sev, 4),
                "mean_urgency": round(mean_urg, 4),
                "max_severity": round(max_sev, 4),
                "mean_reliability": round(mean_rel, 4),
            },
        )
        state.perception = result
        state.bump_version("perception")
        return result
