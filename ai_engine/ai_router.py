"""Route candidate batches; OpenAI produces all final evaluations."""
from config.settings import RESUME_THRESHOLD
from ai_engine.jev_client import screen_candidates
from ai_engine.openai_client import evaluate_candidates
from ai_engine.response_parser import validate_results


def evaluate_batch(candidates, job_role, job_description, salary, shortlist_size):
    usable = [c for c in candidates if c["extraction_status"] == "ok"]
    if not usable:
        raise ValueError("No resumes were successfully extracted.")
    if len(candidates) > RESUME_THRESHOLD:
        selected_ids = screen_candidates(usable, job_role, job_description)
        by_id = {c["candidate_id"]: c for c in usable}
        if not isinstance(selected_ids, list) or not selected_ids or any(i not in by_id for i in selected_ids):
            raise ValueError("Jev returned invalid candidate IDs.")
        final_candidates = [by_id[i] for i in selected_ids]
    else:
        final_candidates = usable
    result = evaluate_candidates(final_candidates, job_role, job_description, salary, shortlist_size)
    return validate_results(result, final_candidates)
