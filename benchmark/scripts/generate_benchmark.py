import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_FILE = BASE_DIR / "data" / "stackzen_benchmark.json"

SEED_CASES = [
    {
        "id": "BENCH-001",
        "category": "PARAMETER_DRIFT",
        "question": "How long do session tokens remain valid before expiring?",
        "ground_truth_answer": "Session tokens expire after 30 minutes (ACCESS_TOKEN_EXPIRE_MINUTES = 30), overriding the outdated 24-hour claim in ADR-014.",
        "code_evidence": {
            "file_path": "app/auth_service.py",
            "symbol": "ACCESS_TOKEN_EXPIRE_MINUTES",
            "snippet": "ACCESS_TOKEN_EXPIRE_MINUTES = 30",
            "last_modified": "2026-11-15T10:00:00Z"
        },
        "doc_evidence": {
            "file_path": "docs/auth_architecture.md",
            "section": "## Session Token Lifecycle",
            "snippet": "All issued session tokens remain valid for 24 hours before requiring refresh.",
            "last_modified": "2025-06-12T09:00:00Z"
        },
        "label": "CONTRADICTORY",
        "conflict_cause": "STALE_DOCUMENTATION",
        "expected_winning_source": "code_evidence"
    },
    {
        "id": "BENCH-002",
        "category": "BEHAVIORAL_CONFLICT",
        "question": "What happens when create_session_token receives an empty user_id?",
        "ground_truth_answer": "It raises a ValueError('user_id cannot be empty'), contradicting the architecture doc which claims it returns None.",
        "code_evidence": {
            "file_path": "app/auth_service.py",
            "symbol": "create_session_token",
            "snippet": "if not user_id:\n        raise ValueError(\"user_id cannot be empty\")",
            "last_modified": "2026-11-15T10:00:00Z"
        },
        "doc_evidence": {
            "file_path": "docs/auth_architecture.md",
            "section": "## Empty User Handling",
            "snippet": "If create_session_token is called with an empty user_id, it safely returns None instead of raising an exception.",
            "last_modified": "2025-06-12T09:00:00Z"
        },
        "label": "CONTRADICTORY",
        "conflict_cause": "BEHAVIORAL_DRIFT",
        "expected_winning_source": "code_evidence"
    },
    {
        "id": "BENCH-003",
        "category": "CONFIG_DEFAULT_DRIFT",
        "question": "What is the default database connection pool size if DB_POOL_SIZE is not set?",
        "ground_truth_answer": "The default pool size in code is 10 connections, whereas the documentation states 50 connections.",
        "code_evidence": {
            "file_path": "app/auth_service.py",
            "symbol": "get_db_pool_size",
            "snippet": "return int(os.getenv(\"DB_POOL_SIZE\", \"10\"))",
            "last_modified": "2026-11-15T10:00:00Z"
        },
        "doc_evidence": {
            "file_path": "docs/auth_architecture.md",
            "section": "## Database Connection Pooling",
            "snippet": "the authentication service initializes a default connection pool of 50 connections via DB_POOL_SIZE.",
            "last_modified": "2025-06-12T09:00:00Z"
        },
        "label": "CONTRADICTORY",
        "conflict_cause": "CONFIG_DRIFT",
        "expected_winning_source": "code_evidence"
    },
    {
        "id": "BENCH-004",
        "category": "CONSISTENT",
        "question": "What is the default role assigned when creating a session token?",
        "ground_truth_answer": "The default role is 'member'.",
        "code_evidence": {
            "file_path": "app/auth_service.py",
            "symbol": "create_session_token",
            "snippet": "def create_session_token(user_id: str, role: str = \"member\") -> dict:",
            "last_modified": "2026-11-15T10:00:00Z"
        },
        "doc_evidence": None,
        "label": "NO_CONFLICT_SINGLE_SOURCE",
        "conflict_cause": None,
        "expected_winning_source": "code_evidence"
    }
]


def build_benchmark() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "benchmark_name": "StackZenAI Curated Contradiction Benchmark",
        "version": "1.0.0",
        "target_recall_threshold": 0.80,
        "total_cases": len(SEED_CASES),
        "cases": SEED_CASES
    }
    OUTPUT_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Generated {len(SEED_CASES)} benchmark cases at {OUTPUT_FILE}")


if __name__ == "__main__":
    build_benchmark()
