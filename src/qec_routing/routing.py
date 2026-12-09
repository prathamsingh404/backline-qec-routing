"""One decision uses the current input and measurements from completed calls only."""
from dataclasses import dataclass
import random
from time import perf_counter_ns as now

from .workloads import Decoders


@dataclass
class Router:
    pair: Decoders
    policy: str
    budget_ns: int
    threshold: int
    risk_threshold: float
    estimates: list[float]
    rng: random.Random
    recent_weight: float
    reference_weight: float
    random_fraction: float
    # Expected post-decision bookkeeping cost, measured on separate warm-up shots.
    reserve_ns: float = 0.

    weight_quantiles: tuple = ()
    step: int = 0
    last_used: tuple = (0, 0)

    def run(self, syndrome):
        start = now()
        policy = self.policy
        weight = risk = predicted = predicted_total = decision_time = None
        if policy in ("syndrome", "deadline", "deadline_fixed", "drift", "fast_then_strong",
                      "deadline_quantile", "deadline_refresh"):
            weight = int(self.pair.weight(syndrome))
        elif policy == "confidence":
            risk = self.pair.fast_risk(syndrome)
        featured = now()

        strong = False
        fallback = False
        escalated = False
        first_ns = None
        if policy in ("static_strong", "deadline_no_weight"):
            strong = True
        elif policy == "random":
            strong = self.rng.random() < self.random_fraction
        elif policy == "confidence":
            strong = risk >= self.risk_threshold
        elif weight is not None:
            threshold = self.threshold
            if policy == "drift" and self.recent_weight > self.reference_weight + 1:
                threshold = max(1, threshold - 1)
            strong = weight >= threshold

        if policy in ("deadline", "deadline_fixed", "deadline_no_weight", "confidence", "deadline_refresh", "deadline_quantile"):
            estimates = self.estimates
            if policy == "deadline_quantile":
                estimates = self.weight_quantiles[int(weight >= 4) + int(weight >= 10)]
            decision_time = now()
            remaining = self.budget_ns - (decision_time - start) - self.reserve_ns
            if estimates[int(strong)] > remaining:
                other = int(not strong)
                if estimates[other] <= remaining:
                    strong = bool(other)
                else:
                    fallback = True
                    strong = estimates[1] < estimates[0]
            if policy == "deadline_refresh":
                oldest = int(self.last_used[1] < self.last_used[0])
                if self.step - self.last_used[oldest] >= 32:
                    strong = bool(oldest)
            predicted = estimates[int(strong)]
            predicted_total = decision_time - start + predicted + self.reserve_ns
        decided = now()
        if policy == "fast_then_strong":
            prediction = self.pair.decode[0](syndrome)
            first_ns = now() - decided
            if strong:
                prediction = self.pair.decode[1](syndrome)
                escalated = True
        else:
            prediction = self.pair.decode[int(strong)](syndrome)
        decoded = now()
        decode_ns = decoded - decided
        if policy in ("deadline", "deadline_no_weight", "confidence", "deadline_refresh"):
            index = int(strong)
            self.estimates[index] += .1 * (decode_ns - self.estimates[index])
            if policy == "deadline_refresh":
                self.step += 1
                self.last_used = ((self.last_used[0], self.step) if index else
                                  (self.step, self.last_used[1]))
        elif policy == "drift":
            self.recent_weight += .05 * (weight - self.recent_weight)
        end = now()
        return (int(strong), int(escalated), int(fallback), weight, risk, predicted, predicted_total,
                featured-start, decided-featured, first_ns, decode_ns, end-decoded, end-start,
                prediction)
