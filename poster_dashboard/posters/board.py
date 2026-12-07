class PosterBoard:
    def __init__(self, columns=4):
        self.columns = columns
        self.posters = {}

    def register(self, poster):
        if poster.number in self.posters:
            raise ValueError(f"이미 등록된 번호: {poster.number}")
        self.posters[poster.number] = poster

    def find(self, number):
        return self.posters.get(number)

    def update(self, number, title=None, track=None):
        poster = self.find(number)
        if poster is None:
            raise KeyError(number)
        poster.revise(title, track)
        return poster

    def remove(self, number):
        return self.posters.pop(number, None)

    def search(self, query):
        found = []
        for poster in self.posters.values():
            if poster.matches(query):
                found.append(poster)
        return found

    def by_track(self):
        groups = {}
        for poster in self.posters.values():
            groups.setdefault(poster.track, []).append(poster)
        return groups

    def position_of(self, number):
        ordered = sorted(self.posters)
        if number not in ordered:
            return None
        index = ordered.index(number)
        return index // self.columns + 1, index % self.columns + 1
