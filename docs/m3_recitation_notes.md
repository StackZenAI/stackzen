# M3 · Secondary Source Ingestion (StackZenAI — CSM-C04)

## 1. Equations (Math First)
- **Linking rule:** $\text{Link}(c, v) = \mathbb{I}[(\text{method}_c = \text{method}_v \land \text{path}_c = \text{path}_v) \lor (\text{op}_c = \text{name}_v)]$
- **Structural conflict check:** $c_{\text{struct}}(c, v) = \mathbb{I}[\text{Params}(c) \neq \text{Params}(v)]$
- **Link precision:** $\text{Precision}_{\text{link}} = \frac{|\mathcal{L}_{\text{pred}} \cap \mathcal{L}_{\text{true}}|}{|\mathcal{L}_{\text{pred}}|}$

## 2. Secondary Source Choice
- Selected **OpenAPI 3.0.3** (`specs/openapi.yaml`) over MADR prose ADRs so HTTP methods, paths, and parameter names can be checked deterministically against AST/route symbols before running multi-agent debate.

## 3. Recap Card
- **Equation:** $\text{Precision}_{\text{link}} = \frac{|\mathcal{L}_{\text{pred}} \cap \mathcal{L}_{\text{true}}|}{|\mathcal{L}_{\text{pred}}|}$
- **Code file:** `src/m3_secondary_ingestion.py`
- **Insight:** Deterministic schema-to-code linking catches parameter drift (`ttl_minutes` vs `ttl_seconds`) and removed endpoints before LLM debate.
- **Future work:** Use `PyGithub` (`GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET`) to attach live GitHub Issues and PRs for drifted endpoints.
