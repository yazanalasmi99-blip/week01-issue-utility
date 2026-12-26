import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from .models import Issue

VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"open", "in_progress", "closed"}
PRIORITY_RANK = {"high": 1, "medium": 2, "low": 3}


class IssueProcessor:
    def __init__(self) -> None:
        self.issues: List[Issue] = []
        self.by_id: Dict[int, Issue] = {}
        self.errors: List[str] = []

    def load_from_json(self, file_path: str) -> None:
        path = Path(file_path)
        try:
            raw_data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            self.errors.append(f"Failed to read file: {exc}")
            return

        if not isinstance(raw_data, list):
            self.errors.append("JSON root must be a list of issue records.")
            return

        seen_ids = set()
        for index, item in enumerate(raw_data):
            is_valid, message = self._validate(item, seen_ids, index)
            if not is_valid:
                self.errors.append(message)
                continue

            issue = Issue(
                id=item["id"],
                title=item["title"].strip(),
                priority=item["priority"].strip().lower(),
                status=item["status"].strip().lower(),
            )
            seen_ids.add(issue.id)
            self.issues.append(issue)
            self.by_id[issue.id] = issue

    @staticmethod
    def _validate(item: dict, seen_ids: set, index: int) -> Tuple[bool, str]:
        if not isinstance(item, dict):
            return False, f"Record #{index}: not an object."

        issue_id = item.get("id")
        title = item.get("title")
        priority = str(item.get("priority", "")).strip().lower()
        status = str(item.get("status", "")).strip().lower()

        if not isinstance(issue_id, int) or isinstance(issue_id, bool) or issue_id <= 0:
            return False, f"Record #{index}: invalid id '{issue_id}'."
        if issue_id in seen_ids:
            return False, f"Record #{index}: duplicate id '{issue_id}'."
        if not isinstance(title, str) or not title.strip():
            return False, f"Record #{index}: title is required."
        if priority not in VALID_PRIORITIES:
            return False, f"Record #{index}: invalid priority '{priority}'."
        if status not in VALID_STATUSES:
            return False, f"Record #{index}: invalid status '{status}'."

        return True, ""

    def search_by_title(self, keyword: str) -> List[Issue]:
        q = keyword.strip().lower()
        return [i for i in self.issues if q in i.title.lower()]

    def find_by_id(self, issue_id: int) -> Optional[Issue]:
        return self.by_id.get(issue_id)

    def sorted_by_priority(self) -> List[Issue]:
        return sorted(self.issues, key=lambda i: (PRIORITY_RANK[i.priority], i.id))

    def summary(self) -> str:
        by_status = {s: 0 for s in VALID_STATUSES}
        for i in self.issues:
            by_status[i.status] += 1

        lines = [
            f"Valid issues: {len(self.issues)}",
            f"Invalid/skipped records: {len(self.errors)}",
            f"By status: {by_status}",
        ]
        if self.errors:
            lines.append("Errors:")
            lines.extend(f"  - {err}" for err in self.errors)
        return "\n".join(lines)