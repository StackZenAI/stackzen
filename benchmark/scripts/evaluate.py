
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)
from transformers import pipeline


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "data" / "stackzen_benchmark.json"
OUTPUT_FILE = BASE_DIR / "results" / "evaluation_results.json"

MODEL_NAME = "cross-encoder/nli-deberta-v3-base"
TFIDF_THRESHOLD = 0.15

LABELS = ["NO_CONFLICT", "CONTRADICTORY"]


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    cases = data["cases"]

    texts = []
    actual = []

    for case in cases:
        code = case["code_evidence"]["snippet"]
        doc_data = case.get("doc_evidence")

        if doc_data is None:
            doc = ""
        else:
            doc = doc_data["snippet"]

        texts.append(code + " [SEP] " + doc)

        if case["label"] == "CONTRADICTORY":
            actual.append("CONTRADICTORY")
        else:
            actual.append("NO_CONFLICT")

    return cases, texts, actual


def evaluate(actual, predicted):
    return {
        "accuracy": accuracy_score(actual, predicted),
        "precision": precision_score(
            actual,
            predicted,
            pos_label="CONTRADICTORY",
            zero_division=0,
        ),
        "recall": recall_score(
            actual,
            predicted,
            pos_label="CONTRADICTORY",
            zero_division=0,
        ),
        "f1_score": f1_score(
            actual,
            predicted,
            pos_label="CONTRADICTORY",
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(
            actual,
            predicted,
            labels=LABELS,
        ).tolist(),
        "classification_report": classification_report(
            actual,
            predicted,
            labels=LABELS,
            zero_division=0,
            output_dict=True,
        ),
    }


def run_tfidf(cases):
    documents = []

    for case in cases:
        code = case["code_evidence"]["snippet"]
        doc_data = case.get("doc_evidence")
        doc = doc_data["snippet"] if doc_data else ""

        documents.append(code + " " + doc)

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(documents)

    predictions = []
    similarities = []

    for index, case in enumerate(cases):
        doc_data = case.get("doc_evidence")

        if doc_data is None:
            similarity = 0.0
        else:
            code_vector = vectorizer.transform([
                case["code_evidence"]["snippet"]
            ])
            doc_vector = vectorizer.transform([
                doc_data["snippet"]
            ])

            similarity = float(
                cosine_similarity(code_vector, doc_vector)[0][0]
            )

        similarities.append(similarity)

        if doc_data is not None and similarity < TFIDF_THRESHOLD:
            predictions.append("CONTRADICTORY")
        else:
            predictions.append("NO_CONFLICT")

    return predictions, similarities


def run_nli(cases):
    classifier = pipeline(
        "text-classification",
        model=MODEL_NAME,
        device=-1,
        top_k=None,
    )

    predictions = []
    scores = []

    for case in cases:
        doc_data = case.get("doc_evidence")

        if doc_data is None:
            predictions.append("NO_CONFLICT")
            scores.append(None)
            continue

        code = case["code_evidence"]["snippet"]
        doc = doc_data["snippet"]

        result = classifier(
            {
                "text": doc,
                "text_pair": code,
            },
            truncation=True,
        )

        probabilities = {
            item["label"].lower(): float(item["score"])
            for item in result
        }

        contradiction_score = probabilities.get(
            "contradiction",
            probabilities.get("label_0", 0.0),
        )

        scores.append(contradiction_score)

        if contradiction_score >= 0.5:
            predictions.append("CONTRADICTORY")
        else:
            predictions.append("NO_CONFLICT")

    return predictions, scores


def main():
    cases, texts, actual = load_data()

    print("\nStackZen AI Benchmark Evaluation")
    print("=" * 45)
    print(f"Total cases: {len(cases)}")
    print(f"Contradictory cases: {actual.count('CONTRADICTORY')}")
    print(f"No-conflict cases: {actual.count('NO_CONFLICT')}")

    print("\nRunning TF-IDF baseline...")
    tfidf_predictions, similarities = run_tfidf(cases)
    tfidf_results = evaluate(actual, tfidf_predictions)

    print("Running NLI model...")
    nli_predictions, nli_scores = run_nli(cases)
    nli_results = evaluate(actual, nli_predictions)

    results = {
        "benchmark": "StackZenAI Curated Contradiction Benchmark",
        "total_cases": len(cases),
        "warning": (
            "Only four cases are available. Results are preliminary "
            "and must not be treated as reliable model accuracy."
        ),
        "models": {
            "tfidf": {
                "threshold": TFIDF_THRESHOLD,
                "predictions": tfidf_predictions,
                "similarities": similarities,
                "metrics": tfidf_results,
            },
            "nli": {
                "model": MODEL_NAME,
                "predictions": nli_predictions,
                "contradiction_scores": nli_scores,
                "metrics": nli_results,
            },
        },
        "actual_labels": actual,
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    for name, model_results in results["models"].items():
        metrics = model_results["metrics"]

        print(f"\n{name.upper()} RESULTS")
        print("-" * 30)
        print(f"Accuracy:  {metrics['accuracy']:.4f}")
        print(f"Precision: {metrics['precision']:.4f}")
        print(f"Recall:    {metrics['recall']:.4f}")
        print(f"F1-score:  {metrics['f1_score']:.4f}")
        print("Confusion matrix:")
        print(metrics["confusion_matrix"])

    print(f"\nResults saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
