class DashboardOptions:
    def __init__(self):
        self.title = "포스터 세션 현황"
        self.width = 48
        self.show_warnings = True
        self.top_limit = 3
        self.locale = "ko"
        self.refresh_seconds = 60

    def rename(self, title):
        self.title = title.strip() or self.title

    def resize(self, width):
        self.width = max(32, min(width, 100))

    def toggle_warnings(self):
        self.show_warnings = not self.show_warnings

    def limit_top(self, limit):
        self.top_limit = max(1, limit)

    def use_locale(self, locale):
        if locale in ("ko", "en"):
            self.locale = locale

    def refresh_every(self, seconds):
        self.refresh_seconds = max(10, seconds)


class TextRenderer:
    def __init__(self, options):
        self.options = options

    def rule(self, char="-"):
        return char * self.options.width

    def header(self, totals):
        counts = f"포스터 {totals['posters']} · 트랙 {totals['tracks']} · 방문 {totals['visits']}"
        return [self.rule("="), self.options.title, counts, self.rule("=")]

    def table(self, title, rows):
        lines = [title]
        if not rows:
            lines.append("  (없음)")
            return lines
        for row in rows:
            cells = []
            for cell in row:
                if isinstance(cell, (int, float)):
                    cells.append(f"{cell:>6}")
                else:
                    cells.append(f"{cell:<18}")
            lines.append("  " + " ".join(cells))
        return lines

    def render(self, summary):
        lines = self.header(summary.totals())
        lines += self.table("트랙별", summary.track_rows())
        lines += self.table("세션별", summary.session_rows())
        lines += self.table("상위 포스터", summary.top_rows(self.options.top_limit))
        if self.options.show_warnings:
            notes = summary.warnings()
            if notes:
                lines.append("확인 필요")
                for note in notes:
                    lines.append("  - " + note)
        lines.append(self.rule())
        return "\n".join(lines)
