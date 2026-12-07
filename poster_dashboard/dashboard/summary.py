from poster_dashboard.feedback.scoring import grade_of


class SummaryBuilder:
    def __init__(self, board, schedule, visit_log, score_card):
        self.board = board
        self.schedule = schedule
        self.visit_log = visit_log
        self.score_card = score_card

    def totals(self):
        posters = list(self.board.posters.values())
        visits = sum(self.visit_log.count_for(poster.number) for poster in posters)
        return {
            "posters": len(posters),
            "tracks": len(self.board.by_track()),
            "visits": visits,
        }

    def track_rows(self):
        rows = []
        for track, posters in sorted(self.board.by_track().items()):
            visits = 0
            for poster in posters:
                visits += self.visit_log.count_for(poster.number)
            rows.append((track, len(posters), visits))
        return rows

    def session_rows(self):
        rows = []
        for session in self.schedule.sessions:
            visits = 0
            for number in session.poster_numbers:
                visits += self.visit_log.count_for(number)
            rows.append((session.name, len(session.poster_numbers), visits))
        return rows

    def top_rows(self, limit=3):
        posters = list(self.board.posters.values())
        rows = []
        for score, poster in self.score_card.ranking(posters)[:limit]:
            rows.append((poster.label(), score, grade_of(score)))
        return rows

    def warnings(self):
        notes = []
        numbers = sorted(self.board.posters)
        for number in self.schedule.unassigned(numbers):
            notes.append(f"#{number} 세션 미배정")
        for number in self.score_card.review_book.missing(numbers):
            notes.append(f"#{number} 심사 부족")
        return notes
