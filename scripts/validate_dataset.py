#!/usr/bin/env python3
"""Validate the small JSONL conversation dataset without third-party packages."""

import argparse
import json
from collections import Counter
from pathlib import Path


ALLOWED_ROLES = {"system", "user", "assistant"}


def validate_dataset(path):
    categories = Counter()
    records = 0
    with Path(path).open(encoding="utf-8") as dataset_file:
        for line_number, raw_line in enumerate(dataset_file, start=1):
            if not raw_line.strip():
                continue
            try:
                example = json.loads(raw_line)
            except json.JSONDecodeError as error:
                raise ValueError(f"line {line_number}: invalid JSON: {error.msg}") from error
            if not isinstance(example, dict):
                raise ValueError(f"line {line_number}: each record must be a JSON object")

            category = example.get("category")
            messages = example.get("messages")
            if not isinstance(category, str) or not category.strip():
                raise ValueError(f"line {line_number}: category must be a non-empty string")
            if not isinstance(messages, list) or len(messages) < 3:
                raise ValueError(f"line {line_number}: messages must contain system, user, and assistant")

            roles = []
            for message in messages:
                if not isinstance(message, dict):
                    raise ValueError(f"line {line_number}: each message must be an object")
                role = message.get("role")
                content = message.get("content")
                if role not in ALLOWED_ROLES:
                    raise ValueError(f"line {line_number}: unsupported message role {role!r}")
                if not isinstance(content, str) or not content.strip():
                    raise ValueError(f"line {line_number}: message content must be a non-empty string")
                roles.append(role)

            if roles[0] != "system" or "user" not in roles or roles[-1] != "assistant":
                raise ValueError(
                    f"line {line_number}: conversations must start with system, "
                    "contain a user message, and end with assistant"
                )
            records += 1
            categories[category] += 1

    if records == 0:
        raise ValueError("dataset contains no examples")
    return records, categories


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dataset",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "devops_sre_seed.jsonl",
        help="JSONL file to validate (defaults to the starter dataset)",
    )
    args = parser.parse_args()
    try:
        records, categories = validate_dataset(args.dataset)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Valid: {records} examples across {len(categories)} categories")
    for category, count in sorted(categories.items()):
        print(f"  {category}: {count}")


if __name__ == "__main__":
    main()
