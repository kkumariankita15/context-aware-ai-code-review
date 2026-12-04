"""Review orchestration: runs each agent and calculates the combined review score."""

from typing import Any

from ..config import settings
from ..knowledge import search_context
from .architecture import ArchitectureAgent
from .common import Finding, SEVERITY_ORDER, parse_diff
from .context_agent import optional_llm_review
from .quality import QualityAgent
from .security import SecurityAgent
from .standards import StandardsAgent


def run_review(diff: str) -> tuple[list[Finding], int, str, list[dict[str, Any]]]:
    """Run specialist and optional context-aware agents over a pull request diff."""
    lines = parse_diff(diff)
    context = search_context(diff[:5000])
    agents = [SecurityAgent(), ArchitectureAgent(), StandardsAgent(), QualityAgent()]
    findings: list[Finding] = []
    for agent in agents:
        findings.extend(agent.run(lines, context))
    llm_findings, llm_completed = optional_llm_review(diff, context)
    findings.extend(llm_findings)

    # Keep one finding for each rule and source location.
    unique = {}
    for item in findings:
        key = (item["rule_id"], item["file"], item["line"], item["title"])
        unique[key] = item
    findings = sorted(
        unique.values(),
        key=lambda item: SEVERITY_ORDER.get(item["severity"], 0),
        reverse=True,
    )
    weights = {"critical": 25, "high": 12, "medium": 6, "low": 2, "info": 0}
    penalty = sum(weights.get(item["severity"], 0) for item in findings)
    score = max(0, 100 - penalty)
    summary = (
        f"Analyzed {len(lines)} added lines with {len(agents)} specialist agents. "
        f"Found {len(findings)} actionable or informational observations."
    )
    if llm_completed:
        model = (
            settings.ollama_model
            if settings.llm_provider == "ollama"
            else settings.openai_model
        )
        summary += f" LLM review completed with {settings.llm_provider} ({model})."
    elif settings.llm_enabled:
        summary += (
            f" The configured {settings.llm_provider} LLM review did not complete; "
            "only specialist-agent findings are included."
        )
    return findings, score, summary, context
