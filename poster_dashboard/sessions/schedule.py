class Session:
    def __init__(self, name, start_hour, end_hour):
        self.name = name
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.poster_numbers = []

    def assign(self, number):
        if number not in self.poster_numbers:
            self.poster_numbers.append(number)

    def unassign(self, number):
        if number in self.poster_numbers:
            self.poster_numbers.remove(number)

    def duration(self):
        return self.end_hour - self.start_hour

    def overlaps(self, other):
        return self.start_hour < other.end_hour and other.start_hour < self.end_hour

    def is_open(self, hour):
        return self.start_hour <= hour < self.end_hour


class Schedule:
    def __init__(self):
        self.sessions = []

    def add_session(self, session):
        for existing in self.sessions:
            if existing.overlaps(session):
                raise ValueError(f"{existing.name} 세션과 시간이 겹친다")
        self.sessions.append(session)

    def session_named(self, name):
        for session in self.sessions:
            if session.name == name:
                return session
        return None

    def reschedule(self, name, start_hour, end_hour):
        session = self.session_named(name)
        if session is None:
            raise KeyError(name)
        moved = Session(name, start_hour, end_hour)
        for other in self.sessions:
            if other is not session and other.overlaps(moved):
                raise ValueError(f"{other.name} 세션과 시간이 겹친다")
        session.start_hour = start_hour
        session.end_hour = end_hour
        return session

    def remove_session(self, name):
        session = self.session_named(name)
        if session is None:
            return False
        self.sessions.remove(session)
        return True

    def session_of(self, number):
        for session in self.sessions:
            if number in session.poster_numbers:
                return session
        return None

    def open_sessions(self, hour):
        return [session for session in self.sessions if session.is_open(hour)]

    def unassigned(self, numbers):
        missing = []
        for number in numbers:
            if self.session_of(number) is None:
                missing.append(number)
        return missing
