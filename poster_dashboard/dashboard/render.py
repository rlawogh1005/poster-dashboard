from pathlib import Path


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


class CompactRenderer(TextRenderer):
    def header(self, totals):
        return [f"{self.options.title}: 포스터 {totals['posters']} · 방문 {totals['visits']}"]

    def table(self, title, rows):
        raise NotImplementedError("한 줄 화면에는 표를 그리지 않는다")

    def render(self, summary):
        return "\n".join(self.header(summary.totals()))


def extension_of(kind):
    if kind == "csv":
        return ".csv"
    elif kind == "markdown":
        return ".md"
    elif kind == "html":
        return ".html"
    else:
        return ".txt"


def export_report(summary, kind, path):
    totals = summary.totals()
    lines = []
    if kind == "csv":
        lines.append("구분,이름,포스터,방문")
        for track, count, visits in summary.track_rows():
            if "," in track:
                track = '"' + track + '"'
            lines.append(f"트랙,{track},{count},{visits}")
        for name, count, visits in summary.session_rows():
            if "," in name:
                name = '"' + name + '"'
            lines.append(f"세션,{name},{count},{visits}")
        lines.append(f"합계,,{totals['posters']},{totals['visits']}")
    elif kind == "markdown":
        lines.append("| 구분 | 이름 | 포스터 | 방문 |")
        lines.append("| --- | --- | --- | --- |")
        for track, count, visits in summary.track_rows():
            if visits == 0:
                lines.append(f"| 트랙 | {track} | {count} | - |")
            else:
                lines.append(f"| 트랙 | {track} | {count} | {visits} |")
        for name, count, visits in summary.session_rows():
            if visits == 0:
                lines.append(f"| 세션 | {name} | {count} | - |")
            else:
                lines.append(f"| 세션 | {name} | {count} | {visits} |")
        lines.append(f"| 합계 | | {totals['posters']} | {totals['visits']} |")
    elif kind == "html":
        lines.append("<table>")
        lines.append("<tr><th>구분</th><th>이름</th><th>포스터</th><th>방문</th></tr>")
        for track, count, visits in summary.track_rows():
            if visits == 0:
                lines.append(f'<tr class="empty"><td>트랙</td><td>{track}</td><td>{count}</td><td>0</td></tr>')
            else:
                lines.append(f"<tr><td>트랙</td><td>{track}</td><td>{count}</td><td>{visits}</td></tr>")
        for name, count, visits in summary.session_rows():
            if visits == 0:
                lines.append(f'<tr class="empty"><td>세션</td><td>{name}</td><td>{count}</td><td>0</td></tr>')
            else:
                lines.append(f"<tr><td>세션</td><td>{name}</td><td>{count}</td><td>{visits}</td></tr>")
        lines.append("</table>")
    else:
        for track, count, visits in summary.track_rows():
            lines.append(f"{track} {count} {visits}")
        for name, count, visits in summary.session_rows():
            lines.append(f"{name} {count} {visits}")
    target = Path(path + extension_of(kind))
    handle = target.open("w", encoding="utf-8")
    handle.write("\n".join(lines))
    return target
