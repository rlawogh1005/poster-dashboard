import sys

from poster_dashboard.dashboard.render import DashboardOptions, TextRenderer
from poster_dashboard.dashboard.summary import SummaryBuilder
from poster_dashboard.feedback.review import Review, ReviewBook
from poster_dashboard.feedback.scoring import ScoreCard
from poster_dashboard.posters.board import PosterBoard
from poster_dashboard.posters.poster import Author, Poster
from poster_dashboard.sessions.schedule import Schedule, Session
from poster_dashboard.sessions.visits import VisitLog

POSTERS = [
    (1, "코드 구조를 네 계층으로 그리기", "소프트웨어", [("김하늘", "가람대"), ("오지호", "다온대")]),
    (2, "측정 지표로 본 응집도", "소프트웨어", [("이도윤", "가람대")]),
    (3, "센서 데이터 이상 탐지", "데이터", [("박서연", "나래연구소")]),
    (4, "작은 모델로 요약하기", "데이터", [("최민준", "다온대")]),
    (5, "교실 안 공기질 지도", "환경", [("정유진", "나래연구소")]),
    (6, "제출 뒤 철회한 포스터", "환경", [("한지우", "다온대")]),
]


def build_board():
    board = PosterBoard(columns=3)
    for number, title, track, people in POSTERS:
        poster = Poster(number, title, track)
        for name, affiliation in people:
            poster.add_author(Author(name, affiliation))
        poster.add_keyword(track)
        board.register(poster)
    return board


def build_schedule():
    schedule = Schedule()
    morning = Session("오전", 10, 12)
    afternoon = Session("오후", 14, 16)
    for number in (1, 2, 3):
        morning.assign(number)
    for number in (4, 6):
        afternoon.assign(number)
    schedule.add_session(morning)
    schedule.add_session(afternoon)
    return schedule


def collect_feedback():
    visit_log = VisitLog()
    for index in range(36):
        visit_log.record(f"방문자{index % 12}", index % 4 + 1, index % 7)
    review_book = ReviewBook()
    review_book.submit(Review("심사A", 1, 5, 4, 5, "그림이 분명하다"))
    review_book.submit(Review("심사B", 1, 4, 5, 4))
    review_book.submit(Review("심사A", 2, 4, 3, 4))
    review_book.submit(Review("심사B", 2, 3, 4, 3, "예시가 더 필요하다"))
    review_book.submit(Review("심사A", 3, 5, 5, 3))
    review_book.submit(Review("심사B", 4, 3, 3, 4))
    review_book.submit(Review("심사A", 6, 2, 2, 2))
    visit_log.record("방문자0", 6, 3)
    return visit_log, review_book


def revise_program(board, schedule, visit_log):
    board.update(2, title="측정 지표로 본 클래스 응집도")
    schedule.reschedule("오후", 13, 15)
    schedule.add_session(Session("저녁", 18, 19))
    schedule.remove_session("저녁")
    visit_log.visits[0].amend(6)


def withdraw_poster(number, board, schedule, visit_log, review_book):
    poster = board.remove(number)
    if poster is None:
        return
    session = schedule.session_of(number)
    if session:
        session.unassign(number)
    visits = visit_log.discard(number)
    reviews = review_book.withdraw(number)
    print(f"{poster.label()} 철회: 방문 {visits}건, 심사 {reviews}건 삭제")


def build_options(arguments):
    options = DashboardOptions()
    options.rename("포스터 세션 현황판")
    options.resize(52)
    options.limit_top(3)
    options.use_locale("ko")
    options.refresh_every(30)
    if "--quiet" in arguments:
        options.toggle_warnings()
    return options


def print_winners(board, schedule, score_card):
    print("트랙별 1위")
    winners = score_card.winners(list(board.posters.values()))
    for track, (poster, score) in sorted(winners.items()):
        row, column = board.position_of(poster.number)
        session = schedule.session_of(poster.number)
        place = "세션 미정"
        if session:
            place = f"{session.name} {session.duration()}시간"
        joint = ""
        if poster.is_joint():
            joint = " · 공동 연구"
        print(f"  {track}: {poster.label()} / {poster.presenter().display_name()}{joint}")
        print(f"    {row}줄 {column}칸, {place}, {score}점")
        for review in score_card.review_book.reviews_for(poster.number):
            print("    " + review.summary())


def print_traffic(board, schedule, visit_log, hour):
    names = [session.name for session in schedule.open_sessions(hour)]
    print(f"{hour}시에 열린 세션: {', '.join(names) or '없음'}")
    for number, count in visit_log.busiest(2):
        people = len(visit_log.unique_visitors(number))
        engaged = visit_log.engaged(number)
        print(f"  {board.find(number).label()}: 방문 {count}회({people}명), 오래 머문 방문 {engaged}회")


def main():
    board = build_board()
    schedule = build_schedule()
    visit_log, review_book = collect_feedback()
    revise_program(board, schedule, visit_log)
    withdraw_poster(6, board, schedule, visit_log, review_book)
    score_card = ScoreCard(review_book, visit_log, bonus_tracks=("환경",))
    summary = SummaryBuilder(board, schedule, visit_log, score_card)

    print(TextRenderer(build_options(sys.argv[1:])).render(summary))
    print_winners(board, schedule, score_card)
    print_traffic(board, schedule, visit_log, 10)
    print("심사자:", ", ".join(review_book.reviewers()))
    print("'지표' 검색:", ", ".join(poster.label() for poster in board.search("지표")))


if __name__ == "__main__":
    main()
