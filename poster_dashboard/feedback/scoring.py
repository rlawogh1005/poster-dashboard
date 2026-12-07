WEIGHTS = {"clarity": 0.4, "novelty": 0.4, "design": 0.2}


def grade_of(score):
    if score >= 90:
        return "최우수"
    if score >= 80:
        return "우수"
    if score >= 65:
        return "보통"
    return "보완 필요"


def score_poster(reviews, visit_count, average_minutes, track,
                 weights=None, bonus_tracks=(), penalize_missing=True):
    weights = weights or WEIGHTS
    if not reviews:
        if penalize_missing:
            return 0.0
        return 50.0
    total = 0.0
    for review in reviews:
        part = 0.0
        for name, weight in weights.items():
            value = getattr(review, name)
            if value < 1:
                value = 1
            elif value > 5:
                value = 5
            part += value * weight
        total += part
    score = total / len(reviews) * 20
    if len(reviews) < 2 and penalize_missing:
        score -= 10
    if visit_count >= 30:
        score += 5
    elif visit_count >= 10:
        score += 2
    if average_minutes >= 5:
        score += 3
    elif average_minutes < 1 and visit_count > 0:
        score -= 2
    if track in bonus_tracks:
        score += 2
    if score > 100:
        score = 100.0
    elif score < 0:
        score = 0.0
    return round(score, 1)


class ScoreCard:
    def __init__(self, review_book, visit_log, bonus_tracks=()):
        self.review_book = review_book
        self.visit_log = visit_log
        self.bonus_tracks = bonus_tracks

    def score(self, poster):
        return score_poster(
            self.review_book.reviews_for(poster.number),
            self.visit_log.count_for(poster.number),
            self.visit_log.average_minutes(poster.number),
            poster.track,
            bonus_tracks=self.bonus_tracks,
        )

    def ranking(self, posters):
        rows = [(self.score(poster), poster) for poster in posters]
        rows.sort(key=lambda row: (-row[0], row[1].number))
        return rows

    def winners(self, posters):
        best = {}
        for score, poster in self.ranking(posters):
            if poster.track not in best:
                best[poster.track] = (poster, score)
        return best
