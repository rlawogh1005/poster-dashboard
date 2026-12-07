class Author:
    def __init__(self, name, affiliation):
        self.name = name
        self.affiliation = affiliation

    def display_name(self):
        return f"{self.name} ({self.affiliation})"

    def same_lab(self, other):
        return self.affiliation == other.affiliation


class Poster:
    def __init__(self, number, title, track):
        self.number = number
        self.title = title
        self.track = track
        self.authors = []
        self.keywords = []

    def add_author(self, author):
        if author not in self.authors:
            self.authors.append(author)

    def add_keyword(self, keyword):
        word = keyword.strip().lower()
        if word and word not in self.keywords:
            self.keywords.append(word)

    def revise(self, title=None, track=None):
        if title is not None:
            if not title.strip():
                raise ValueError("제목은 비워 둘 수 없다")
            self.title = title.strip()
        if track is not None:
            self.track = track

    def presenter(self):
        if not self.authors:
            return None
        return self.authors[0]

    def is_joint(self):
        first = self.presenter()
        for author in self.authors[1:]:
            if not first.same_lab(author):
                return True
        return False

    def matches(self, query):
        needle = query.lower()
        if needle in self.title.lower():
            return True
        for keyword in self.keywords:
            if needle in keyword:
                return True
        return False

    def label(self):
        return f"#{self.number} {self.title}"
