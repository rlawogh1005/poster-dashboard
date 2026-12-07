class Visit:
    def __init__(self, visitor, number, minutes):
        self.visitor = visitor
        self.number = number
        self.minutes = minutes

    def amend(self, minutes):
        if minutes < 0:
            raise ValueError("머문 시간은 0 이상이어야 한다")
        self.minutes = minutes

    def is_long(self):
        return self.minutes >= 5

    def is_bounce(self):
        return self.minutes < 1


class VisitLog:
    def __init__(self):
        self.visits = []

    def record(self, visitor, number, minutes):
        if minutes < 0:
            raise ValueError("머문 시간은 0 이상이어야 한다")
        visit = Visit(visitor, number, minutes)
        self.visits.append(visit)
        return visit

    def count_for(self, number):
        count = 0
        for visit in self.visits:
            if visit.number == number:
                count += 1
        return count

    def unique_visitors(self, number):
        return {visit.visitor for visit in self.visits if visit.number == number}

    def engaged(self, number):
        count = 0
        for visit in self.visits:
            if visit.number == number and visit.is_long():
                count += 1
        return count

    def average_minutes(self, number):
        minutes = []
        for visit in self.visits:
            if visit.number == number and not visit.is_bounce():
                minutes.append(visit.minutes)
        if not minutes:
            return 0.0
        return sum(minutes) / len(minutes)

    def discard(self, number):
        kept = [visit for visit in self.visits if visit.number != number]
        removed = len(self.visits) - len(kept)
        self.visits = kept
        return removed

    def busiest(self, limit=3):
        counts = {}
        for visit in self.visits:
            counts[visit.number] = counts.get(visit.number, 0) + 1
        ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        return ordered[:limit]
