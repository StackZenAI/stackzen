from dataclasses import dataclass
import math
from typing import List, Dict


@dataclass
class EvidenceChunk:
    chunk_id: str
    source_type: str       # "code" | "spec" | "adr" | "runbook" | "doc"
    file_path: str
    line_start: int
    line_end: int
    claim: str
    commit_lag: float      # Δt_v in commits (or days)
    nli_support: float     # [0.0, 1.0]
    signature: str | None = None


def recency_weight(commit_lag: float, decay_lambda: float = 0.05) -> float:
    """Computes r_rec = exp(-lambda * max(0, Δt_v))."""
    lag = max(0.0, commit_lag)
    return math.exp(-decay_lambda * lag)


def detect_structural_conflict(a: EvidenceChunk, b: EvidenceChunk) -> bool:
    """Deterministic pre-filter for conflicting typed signatures/contracts."""
    if a.signature and b.signature and a.signature.strip() != b.signature.strip():
        return True
    return False


def calibrate_source_weights(chunks: List[EvidenceChunk]) -> Dict[str, float]:
    """Combines source-type prior, commit-lag recency, and NLI score into normalized weights."""
    type_priors = {
        "code": 1.00,
        "spec": 0.90,
        "adr": 0.80,
        "runbook": 0.75,
        "doc": 0.65,
    }
    raw_scores: Dict[str, float] = {}
    for c in chunks:
        prior = type_priors.get(c.source_type, 0.60)
        rec = recency_weight(c.commit_lag)
        score = prior * (0.5 + 0.5 * rec) * (0.5 + 0.5 * c.nli_support)
        raw_scores[c.chunk_id] = max(score, 1e-6)

    total = sum(raw_scores.values())
    return {k: round(v / total, 4) for k, v in raw_scores.items()}


def synthesize_with_disclosure(query: str, chunks: List[EvidenceChunk]) -> dict:
    weights = calibrate_source_weights(chunks)
    conflicts = []
    for i in range(len(chunks)):
        for j in range(i + 1, len(chunks)):
            if detect_structural_conflict(chunks[i], chunks[j]):
                conflicts.append((chunks[i], chunks[j]))

    ranked = sorted(chunks, key=lambda c: weights[c.chunk_id], reverse=True)
    primary = ranked[0] if ranked else None

    return {
        "query": query,
        "primary_claim": {
            "text": primary.claim if primary else None,
            "citation": f"{primary.file_path}:{primary.line_start}-{primary.line_end}" if primary else None,
            "trust_weight": weights.get(primary.chunk_id, 0.0) if primary else 0.0,
        },
        "structural_conflicts_detected": len(conflicts),
        "disclosed_conflicts": [
            {
                "claim_a": f"{a.claim} [{a.file_path}:{a.line_start}, w={weights[a.chunk_id]}]",
                "claim_b": f"{b.claim} [{b.file_path}:{b.line_start}, w={weights[b.chunk_id]}]",
            }
            for a, b in conflicts
        ],
    }


if __name__ == "__main__":
    sample_chunks = [
        EvidenceChunk(
            chunk_id="c1",
            source_type="code",
            file_path="src/auth/token_service.py",
            line_start=42,
            line_end=58,
            claim="issue_token(user_id: str, ttl_seconds: int = 900) -> dict",
            commit_lag=0.0,
            nli_support=0.95,
            signature="issue_token(user_id: str, ttl_seconds: int) -> dict",
        ),
        EvidenceChunk(
            chunk_id="c2",
            source_type="runbook",
            file_path="docs/runbooks/auth_incident.md",
            line_start=19,
            line_end=24,
            claim="issue_token(user_id, ttl_minutes=60) sets a 1-hour session token.",
            commit_lag=18.0,
            nli_support=0.45,
            signature="issue_token(user_id: str, ttl_minutes: int) -> str",
        ),
    ]
    result = synthesize_with_disclosure("What is the signature and TTL of issue_token?", sample_chunks)
    for k, v in result.items():
        print(f"{k}: {v}")
