"""A cooperative wall-clock budget. Research stops at the deadline; the rest of the budget (a fifth, at most ten
minutes) is headroom for the question review, repairs already in flight and the report."""
import time


class RunBudget:
    def __init__(self, minutes=0, clock=time.monotonic):
        self.clock = clock
        self.started = clock()
        self.total = max(0, minutes * 60)
        self.deadline = self.started + self.total - min(600, self.total / 5)
        self.expired = False

    def remaining(self):
        if not self.total:
            return float("inf")
        return max(0, self.deadline - self.clock())

    def available(self):
        if self.remaining() < 1:
            self.expired = True
            return False
        return True
