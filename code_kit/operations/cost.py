"""Estimate what an activity costs. Every number is an input: put in your own prices and your own measurements."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Activity:
    students: int
    turns_per_student: float
    calls_per_turn: float
    input_tokens_per_call: int
    output_tokens_per_call: int
    price_in_per_million: float
    price_out_per_million: float
    retry_share: float = 0.05
    handover_share: float = 0.10
    minutes_per_handover: float = 6
    minutes_per_review: float = 1.5
    staff_cost_per_hour: float = 0

    def model_cost(self) -> float:
        calls = self.students * self.turns_per_student * self.calls_per_turn * (1 + self.retry_share)
        return calls * (self.input_tokens_per_call * self.price_in_per_million
                        + self.output_tokens_per_call * self.price_out_per_million) / 1_000_000

    def staff_hours(self) -> float:
        return self.students * (self.minutes_per_review + self.handover_share * self.minutes_per_handover) / 60

    def total(self) -> float:
        return self.model_cost() + self.staff_hours() * self.staff_cost_per_hour
