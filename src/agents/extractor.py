from __future__ import annotations

from typing import List

import tiktoken
from pydantic import BaseModel, Field
from pydantic_ai import Agent

from src.agents.prompt import PROMPT


class JobSpec(BaseModel):
    url: str
    company: str
    title: str
    hard_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    domain_knowledge: List[str] = Field(default_factory=list)
    seniority: str = "unknown"
    remote_policy: str = "unknown"


def count_tokens(text: str, model: str = "cl100k_base") -> int:
    """Count tokens in text using tiktoken.

    Args:
        text: The text to count tokens for.
        model: The tokenizer model to use (default: cl100k_base for GPT-4).

    Returns:
        The number of tokens.
    """
    encoding = tiktoken.get_encoding(model)
    return len(encoding.encode(text))


def split_batch_by_token_limit(
    job_descriptions: List[str],
    token_limit: int = 131000,
    model: str = "cl100k_base",
) -> List[List[str]]:
    """Split job descriptions into batches respecting token limit.

    Args:
        job_descriptions: List of job description texts.
        token_limit: Maximum tokens per batch (default: 131,000 for DeepSeek).
        model: Tokenizer model (default: cl100k_base).

    Returns:
        List of batches, where each batch is a list of job descriptions.
    """
    batches: List[List[str]] = []
    current_batch: List[str] = []
    current_tokens = 0

    # Estimate overhead for prompt and formatting (conservative estimate)
    overhead_tokens = count_tokens(PROMPT, model) + 500

    for description in job_descriptions:
        description_tokens = count_tokens(description, model)

        # If adding this description would exceed limit, start new batch
        if current_tokens + description_tokens + overhead_tokens > token_limit:
            if current_batch:
                batches.append(current_batch)
                current_batch = []
                current_tokens = 0

        current_batch.append(description)
        current_tokens += description_tokens

    # Add final batch if not empty
    if current_batch:
        batches.append(current_batch)

    return batches


def extract_job_info(
    job_description: str,
    model: str = "openrouter:deepseek/deepseek-v3.2",
) -> JobSpec:
    """Extract structured job information from a free-text job description.

    Uses pydantic-ai Agent with OpenRouter to extract and validate job information
    as a structured JobSpec instance.

    Args:
        job_description: The full job description text.
        model: OpenRouter model name (e.g., "openai/gpt-4o-mini", "meta-llama/llama-2-7b").

    Returns:
        A validated `JobSpec` instance.
    """
    agent = Agent(
        model,
        output_type=JobSpec,
        instructions=PROMPT,
    )

    result = agent.run_sync(job_description)
    return result.output


def extract_batch_job_infos(
    job_descriptions: List[str],
    model: str = "openrouter:deepseek/deepseek-v3.2",
    token_limit: int = 131000,
) -> List[JobSpec]:
    """Extract structured job information from multiple job descriptions with batching.

    Automatically splits large batches if they exceed the token limit, processes
    each batch through the LLM, and returns all results aggregated.

    Args:
        job_descriptions: List of job description texts.
        model: OpenRouter model name (default: DeepSeek v3.2).
        token_limit: Maximum tokens per batch (default: 131,000).

    Returns:
        A list of validated `JobSpec` instances in the same order as inputs.
    """
    # Split into batches respecting token limit
    batches = split_batch_by_token_limit(
        job_descriptions, token_limit, model="cl100k_base"
    )

    print(
        f"Processing {len(job_descriptions)} job descriptions in {len(batches)} batch(es)"
    )

    # Process each batch and collect results
    all_results: List[JobSpec] = []

    for batch_idx, batch in enumerate(batches, 1):
        print(
            f"Processing batch {batch_idx}/{len(batches)} ({len(batch)} descriptions)"
        )

        agent = Agent(
            model,
            output_type=JobSpec,
            instructions=PROMPT,
        )

        for description in batch:
            result = agent.run_sync(description)
            all_results.append(result.output)

    return all_results
