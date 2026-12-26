from dataclasses import dataclass


@dataclass
class Issue:
    id: int
    title: str
    priority: str
    status: str