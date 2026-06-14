from dataclasses import dataclass

@dataclass
class Clause:

    page: int

    clause_id: str

    category: str

    text: str