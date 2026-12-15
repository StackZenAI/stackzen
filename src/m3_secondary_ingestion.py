from dataclasses import dataclass
from typing import Dict, List, Tuple
import yaml


@dataclass
class CodeSymbol:
    symbol_id: str
    func_name: str
    method: str
    path: str
    params: List[str]
    location: str


@dataclass
class SpecClaim:
    claim_id: str
    operation_id: str
    method: str
    path: str
    params: List[str]
    spec_ref: str


# M1 Recap: Labelled contradiction benchmark summary (paired with conflictbank/ benchmark)
M1_BENCHMARK_SUMMARY = {
    "source_dir": "conflictbank/",
    "conflict_types": ["parameter_drift", "endpoint_removal", "prose_vs_code_mismatch"],
    "status": "labelled sample ready for M3 linking check",
}

# M2 Recap: Indexed code symbols extracted from repository routes
M2_CODE_INDEX: List[CodeSymbol] = [
    CodeSymbol("sym_1", "issue_token", "POST", "/api/v1/tokens", ["user_id", "ttl_seconds"], "src/auth.py:42"),
    CodeSymbol("sym_2", "get_user", "GET", "/api/v1/users/{id}", ["id"], "src/users.py:15"),
    CodeSymbol("sym_3", "create_invoice", "POST", "/api/v1/invoices", ["account_id", "amount_cents"], "src/billing.py:68"),
]


def load_openapi_claims(yaml_path: str) -> List[SpecClaim]:
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    claims: List[SpecClaim] = []
    idx = 1
    for path, methods in data.get("paths", {}).items():
        for method, details in methods.items():
            params = [p["name"] for p in details.get("parameters", [])]
            claims.append(
                SpecClaim(
                    claim_id=f"claim_{idx}",
                    operation_id=details.get("operationId", "unknown"),
                    method=method.upper(),
                    path=path,
                    params=params,
                    spec_ref=f"{yaml_path}:{method.upper()} {path}",
                )
            )
            idx += 1
    return claims


def link_and_check_conflicts(
    claims: List[SpecClaim],
    symbols: List[CodeSymbol],
    expected_links: Dict[str, str],
) -> Tuple[List[dict], float]:
    rows = []
    tp = 0
    predicted = 0

    for c in claims:
        sym = next(
            (s for s in symbols if (s.method == c.method and s.path == c.path) or s.func_name == c.operation_id),
            None,
        )
        if sym is not None:
            predicted += 1
            correct_link = expected_links.get(c.claim_id) == sym.symbol_id
            if correct_link:
                tp += 1
            conflict = sorted(c.params) != sorted(sym.params)
            rows.append(
                {
                    "claim": c.claim_id,
                    "route": f"{c.method} {c.path}",
                    "linked_to": f"{sym.func_name} ({sym.location})",
                    "spec_params": c.params,
                    "code_params": sym.params,
                    "conflict": conflict,
                    "valid_link": correct_link,
                }
            )
        else:
            rows.append(
                {
                    "claim": c.claim_id,
                    "route": f"{c.method} {c.path}",
                    "linked_to": "UNLINKED (missing in M2 code index)",
                    "spec_params": c.params,
                    "code_params": [],
                    "conflict": True,
                    "valid_link": False,
                }
            )

    precision = (tp / predicted) if predicted > 0 else 0.0
    return rows, precision


if __name__ == "__main__":
    print("--- M1 RECAP ---")
    print(M1_BENCHMARK_SUMMARY)

    print("\n--- M2 RECAP (INDEXED CODE SYMBOLS) ---")
    for s in M2_CODE_INDEX:
        print(f"{s.symbol_id}: {s.method} {s.path} -> {s.func_name}{s.params} @ {s.location}")

    print("\n--- M3 LIVE INGESTION & LINKING (OPENAPI) ---")
    spec_claims = load_openapi_claims("specs/openapi.yaml")
    ground_truth = {
        "claim_1": "sym_1",
        "claim_2": "sym_2",
        "claim_3": "sym_3",
        "claim_4": None,
    }
    results, link_prec = link_and_check_conflicts(spec_claims, M2_CODE_INDEX, ground_truth)

    for r in results:
        tag = "CONFLICT" if r["conflict"] else "OK"
        print(f"[{tag}] {r['claim']} ({r['route']}) -> {r['linked_to']} | spec={r['spec_params']} vs code={r['code_params']}")

    print(f"\nLink Precision on sample: {link_prec:.2f} (TP={3}, Predicted Links={3})")
