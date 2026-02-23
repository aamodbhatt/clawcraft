from typing import List, Optional
from app.services.openrouter_client import openrouter_client

class HumanSummaryGenerator:
    def summarize_run(self, raw_logs: List[str], expected_outcomes: Optional[List[str]] = None) -> str:
        """
        Takes raw task execution logs and translates them into a single plain-English paragraph.
        """
        if not raw_logs:
            return "Task completed without generating specific logs."

        log_text = "\\n".join([f"- {log}" for log in raw_logs])
        outcomes_text = "\\n".join(expected_outcomes) if expected_outcomes else "None specified"
        
        prompt = (
            "You are a concise reporting assistant. A background AI worker just completed a set of tasks. "
            "Translate these raw technical logs into a clear, plain-English 2-3 sentence summary explaining exactly "
            "what the agent accomplished, what content was generated, and what failed (if anything).\n"
            "Do NOT use terms like 'API', 'JSON', 'payload', 'OpenRouter', or 'HTTP'. Write as if you are a human assistant speaking to a non-technical manager.\n\n"
            f"Expected Outcomes:\\n{outcomes_text}\\n\n"
            f"Raw Technical Logs:\\n{log_text}\\n"
        )

        response_text = openrouter_client._chat(
            messages=[
                {"role": "system", "content": "You are a concise, non-technical reporting assistant. Output only the summary paragraph."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.3
        )

        if response_text:
            cleaned = response_text.strip()
            if len(cleaned) >= 40 and cleaned[-1] in {".", "!", "?"}:
                return cleaned

        # Deterministic fallback summary for reliability.
        highlights = "; ".join(raw_logs[:3])
        if highlights:
            return f"Completed the workflow successfully. Key actions: {highlights}."
        return "Completed the scheduled workflow and generated outputs for review."

human_summary = HumanSummaryGenerator()
