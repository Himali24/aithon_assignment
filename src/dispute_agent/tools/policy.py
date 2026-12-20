import json
import urllib.request
import re

import pandas as pd

from pathlib import Path

from rank_bm25 import BM25Okapi

from dispute_agent.config import POLICY_FILE


def load_policy(file_path: Path = POLICY_FILE) -> str:
    """Load the original dispute policy document."""

    return file_path.read_text(encoding="utf-8")


def extract_policy_sections(policy_text: str) -> dict:
    """
    Extract numbered policy sections from a Markdown document.

    Args:
        policy_text: Complete policy document as a string.

    Returns:
        Dictionary containing section numbers, titles and content.
    """

    sections = {}

    # Identify section headings
    pattern = r"^##\s+Clause\s+(\d+)\s+—\s+(.+)$"

    # Find all section headings
    matches = list(re.finditer(pattern, policy_text, re.MULTILINE))

    # Iterate through each section
    for i, match in enumerate(matches):
        section_number = match.group(1)
        section_title = match.group(2).strip()

        # Content begins after the current heading
        start = match.end()

        # Content ends before the next heading
        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(policy_text)

        # Extract section content
        content = policy_text[start:end].strip()

        # Remove Markdown separators and document footer
        content = re.sub(r"^---\s*$", "", content, flags=re.MULTILINE)
        content = content.replace("*End of policy.*", "").strip()

        # Store extracted section
        sections[section_number] = {"title": section_title, "content": content}

    return sections


def extract_policy_subclauses(policy_sections: dict) -> dict:
    """
    Extract individual numbered subclauses from policy sections.

    Args:
        policy_sections: Dictionary returned by extract_policy_sections().

    Returns:
        Dictionary of subclauses indexed by clause ID.
    """

    subclauses = {}

    # Identify subclause markers such as **3.1**
    pattern = r"^\*\*(\d+\.\d+)\*\*[ \t]*"

    # Iterate through parent sections
    for section_id, section in policy_sections.items():
        section_title = section["title"]
        content = section["content"]

        # Identify all subclauses within the section
        matches = list(re.finditer(pattern, content, re.MULTILINE))

        if not matches:
            raise ValueError(f"No subclauses found in section {section_id}")

        # Extract individual subclauses
        for i, match in enumerate(matches):
            clause_id = match.group(1)

            # Identify the beginning of clause text
            start = match.end()

            # Identify the end of clause text
            if i + 1 < len(matches):
                end = matches[i + 1].start()
            else:
                end = len(content)

            clause_text = content[start:end].strip()

            # Validate parent-child relationship
            if clause_id.split(".")[0] != section_id:
                raise ValueError(
                    f"Clause {clause_id} does not belong to section {section_id}"
                )

            # Prevent duplicate clause IDs
            if clause_id in subclauses:
                raise ValueError(f"Duplicate clause ID found: {clause_id}")

            # Prevent empty clauses
            if not clause_text:
                raise ValueError(f"Empty clause text found: {clause_id}")

            # Store structured clause
            subclauses[clause_id] = {
                "section_id": section_id,
                "section_title": section_title,
                "clause_id": clause_id,
                "clause_text": clause_text,
            }

    return subclauses


def tokenize_text(text: str) -> list[str]:
    """Normalise and tokenize text for BM25 retrieval."""

    # Convert to lowercase
    text = text.casefold()

    # Remove Markdown formatting
    text = re.sub(r"[*_#`]", " ", text)

    # Normalise numeric amounts such as 10,000
    text = re.sub(r"(?<=\d),(?=\d)", "", text)

    # Extract alphanumeric tokens
    tokens = re.findall(r"\b\w+\b", text)

    return tokens


def build_policy_index(policy_subclauses: dict) -> dict:
    """Build an in-memory BM25 index for policy retrieval."""

    if not policy_subclauses:
        raise ValueError("Policy repository is empty.")

    clause_ids = []
    tokenized_corpus = []

    for clause_id, clause in policy_subclauses.items():

        # Combine section context with clause content
        document = (
            f"{clause['section_title']} "
            f"{clause['clause_text']}"
        )

        tokens = tokenize_text(document)

        clause_ids.append(clause_id)
        tokenized_corpus.append(tokens)

    # Initialise BM25 index
    bm25 = BM25Okapi(tokenized_corpus)

    return {
        "bm25": bm25,
        "clause_ids": clause_ids,
        "corpus": tokenized_corpus,
        "clauses": policy_subclauses
    }


def format_clause(clause: dict) -> str:
    """Format a policy clause for consumption by the agent."""

    return (
        f"Clause {clause['clause_id']} "
        f"— {clause['section_title']}\n"
        f"{clause['clause_text']}"
    )


def get_clause_by_id(
    clause_id: str,
    policy_index: dict
) -> str | None:
    """Retrieve an exact policy clause by its identifier."""

    clause = policy_index["clauses"].get(clause_id)

    if clause is None:
        return None

    return format_clause(clause)


def search_by_similarity(
    query: str,
    policy_index: dict,
    top_k: int = 5
) -> list[str]:
    """Retrieve relevant policy clauses using BM25."""

    if top_k <= 0:
        return []

    tokens = tokenize_text(query)

    if not tokens:
        return []

    scores = policy_index["bm25"].get_scores(tokens)

    ranked_results = sorted(
        zip(policy_index["clause_ids"], scores),
        key=lambda item: item[1],
        reverse=True
    )

    results = []

    for clause_id, score in ranked_results:

        if score <= 0:
            continue

        clause = policy_index["clauses"][clause_id]

        results.append(format_clause(clause))

        if len(results) >= top_k:
            break

    return results


def search_policy(
    query: str,
    policy_index: dict,
    top_k: int = 5
) -> list[str]:
    """
    Search the policy using exact clause identifiers
    or natural language queries.
    """

    query = query.strip()

    if not query:
        return []

    # Identify queries containing only clause references
    clause_pattern = (
        r"(?:clauses?\s+)?"
        r"\d+\.\d+"
        r"(?:\s*,\s*\d+\.\d+)*"
    )

    if re.fullmatch(clause_pattern, query, re.IGNORECASE):

        clause_ids = re.findall(r"\d+\.\d+", query)

        results = []

        for clause_id in dict.fromkeys(clause_ids):

            clause = get_clause_by_id(
                clause_id,
                policy_index
            )

            if clause is not None:
                results.append(clause)

        return results

    # Natural language retrieval
    return search_by_similarity(
        query=query,
        policy_index=policy_index,
        top_k=top_k
    )