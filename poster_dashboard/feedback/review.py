class Review:
    def __init__(self, reviewer, number, clarity, novelty, design, comment=""):
        self.reviewer = reviewer
        self.number = number
        self.clarity = clarity
        self.novelty = novelty
        self.design = design
        self.comment = comment

    def total(self):
        return self.clarity + self.novelty + self.design

    def is_complete(self):
        for value in (self.clarity, self.novelty, self.design):
            if not 1 <= value <= 5:
                return False
        return True

    def summary(self):
        text = f"{self.reviewer}: {self.total()}점"
        if self.comment:
            text += f" - {self.comment}"
        return text


class ReviewBook:
    def __init__(self):
        self.reviews = []

    def submit(self, review):
        if not review.is_complete():
            raise ValueError("점수는 1~5 사이여야 한다")
        for index, existing in enumerate(self.reviews):
            if existing.reviewer == review.reviewer and existing.number == review.number:
                self.reviews[index] = review
                return
        self.reviews.append(review)

    def reviews_for(self, number):
        return [review for review in self.reviews if review.number == number]

    def withdraw(self, number, reviewer=None):
        kept = []
        for review in self.reviews:
            if review.number == number and reviewer in (None, review.reviewer):
                continue
            kept.append(review)
        removed = len(self.reviews) - len(kept)
        self.reviews = kept
        return removed

    def reviewers(self):
        return sorted({review.reviewer for review in self.reviews})

    def missing(self, numbers, minimum=2):
        short = []
        for number in numbers:
            if len(self.reviews_for(number)) < minimum:
                short.append(number)
        return short
