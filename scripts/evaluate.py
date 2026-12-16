"""Opt-in live integration check on three public English sample questions."""
import argparse
import json
from time import perf_counter

from dotenv import load_dotenv

from quizforge.ingest import load
from quizforge.llm import LLMClient, LLMConfig
from quizforge.parse import parse_blocks
from quizforge.validate import has_errors, validate_quiz
from scripts.demo_data import SAMPLE


def evaluate(client: LLMClient) -> dict:
    start = perf_counter()
    quiz = parse_blocks(load(str(SAMPLE)), llm=client)
    answers = {q.num: q.answer for q in quiz.questions}
    reference = {2: ["B"], 3: ["C"], 4: ["D"]}
    usage = client.token_usage
    complete = len(usage) == client.calls and None not in usage
    return {
        "provider": client.config.provider,
        "model": client.config.model,
        "calls": client.calls,
        "elapsed_seconds": round(perf_counter() - start, 3),
        "input_tokens": sum(u[0] for u in usage if u) if complete else None,
        "output_tokens": sum(u[1] for u in usage if u) if complete else None,
        "source_answer_preserved": answers.get(1) == ["A"],
        "exact_matches": sum(answers.get(n) == key for n, key in reference.items()),
        "questions_scored": len(reference),
        "answers": answers,
        "blocked": has_errors(validate_quiz(quiz)),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", required=True, action="store_true",
                        help="Send up to three model requests. Provider charges may apply.")
    parser.parse_args()
    load_dotenv()
    config = LLMConfig(max_calls=3)
    if not config.available():
        parser.error("Configure the provider, endpoint, model and API key in .env first.")
    print(json.dumps(evaluate(LLMClient(config)), indent=2))
