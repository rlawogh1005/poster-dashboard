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


class OperationsDesk:
    def __init__(self, board, schedule, visit_log):
        self.board = board
        self.schedule = schedule
        self.visit_log = visit_log
        self.badges = {}
        self.meals = {}
        self.parking = {}
        self.lost_items = []
        self.announcements = []
        self.volunteers = {}
        self.wifi_codes = {}
        self.incidents = []
        self.opened = False

    def open_doors(self):
        self.opened = True
        self.announcements.append("입장을 시작합니다")

    def close_doors(self):
        self.opened = False
        self.announcements.append("행사를 마칩니다")

    def issue_badge(self, visitor, role):
        if not self.opened:
            raise ValueError("입장 전에는 명찰을 내줄 수 없다")
        self.badges[visitor] = role

    def revoke_badge(self, visitor):
        return self.badges.pop(visitor, None)

    def badge_count(self, role):
        count = 0
        for value in self.badges.values():
            if value == role:
                count += 1
        return count

    def order_meal(self, visitor, menu):
        if visitor not in self.badges:
            raise ValueError("명찰이 있어야 식사를 신청할 수 있다")
        self.meals[visitor] = menu

    def cancel_meal(self, visitor):
        return self.meals.pop(visitor, None)

    def meal_count(self, menu):
        count = 0
        for value in self.meals.values():
            if value == menu:
                count += 1
        return count

    def assign_parking(self, visitor, zone):
        if self.parking_count(zone) >= 2:
            raise ValueError(f"{zone} 구역은 가득 찼다")
        self.parking[visitor] = zone

    def release_parking(self, visitor):
        return self.parking.pop(visitor, None)

    def parking_count(self, zone):
        count = 0
        for value in self.parking.values():
            if value == zone:
                count += 1
        return count

    def report_lost(self, item, place):
        self.lost_items.append((item, place))
        self.announcements.append(f"분실물: {item} ({place})")

    def return_lost(self, item):
        for entry in self.lost_items:
            if entry[0] == item:
                self.lost_items.remove(entry)
                return True
        return False

    def announce(self, text):
        if text.strip():
            self.announcements.append(text.strip())

    def latest_announcements(self, limit=3):
        return self.announcements[-limit:]

    def add_volunteer(self, name, session_name):
        if self.schedule.session_named(session_name) is None:
            raise KeyError(session_name)
        self.volunteers.setdefault(session_name, []).append(name)

    def volunteers_for(self, session_name):
        return list(self.volunteers.get(session_name, []))

    def issue_wifi(self, visitor):
        code = f"POSTER-{len(self.wifi_codes) + 1:03d}"
        self.wifi_codes[visitor] = code
        return code

    def log_incident(self, text, hour):
        self.incidents.append((hour, text))

    def incidents_since(self, hour):
        return [text for logged, text in self.incidents if logged >= hour]

    def crowd_level(self, number):
        visits = self.visit_log.count_for(number)
        if visits >= 9:
            return "혼잡"
        if visits >= 4:
            return "보통"
        return "한산"

    def poster_location(self, number):
        position = self.board.position_of(number)
        session = self.schedule.session_of(number)
        if position is None or session is None:
            return "미정"
        return f"{session.name} {position[0]}줄 {position[1]}칸"

    def status_line(self):
        state = "운영 중" if self.opened else "종료"
        return (
            f"{state} · 명찰 {len(self.badges)} · 식사 {len(self.meals)} · 주차 {len(self.parking)}"
            f" · 분실물 {len(self.lost_items)} · 사고 {len(self.incidents)}"
        )
