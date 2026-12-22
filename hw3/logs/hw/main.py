# === ВАРИАНТ ===
# ДЗ3 · вариант для: Dimantanc
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "api": "Asia/Tokyo",
    "billing": "Asia/Yekaterinburg",
    "cdn": "Europe/Madrid",
    "orders": "Europe/Lisbon",
}
# === КОНЕЦ ВАРИАНТА ===

# === ВАРИАНТ ===
# ДЗ3 · вариант для: Dimantanc
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "api": "Asia/Tokyo",
    "billing": "Asia/Yekaterinburg",
    "cdn": "Europe/Madrid",
    "orders": "Europe/Lisbon",
}
# === КОНЕЦ ВАРИАНТА ===

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
MSK = ZoneInfo("Europe/Moscow")
BASE = Path(__file__).resolve().parent


def read_log(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return path.read_text(encoding="cp1251")


def parse_line(line):
    parts = line.strip().split(" | ", maxsplit=2)

    if len(parts) != 3:
        raise ValueError("Неверный формат строки")

    time_text, level, message = parts

    if level not in LEVELS:
        raise ValueError(f"Неизвестный уровень: {level}")

    if not message.strip():
        raise ValueError("Отсутствует сообщение")

    stamp = datetime.fromisoformat(time_text)

    return stamp, level, message


def analyze(log_dir, server_timezones):
    levels = dict.fromkeys(LEVELS, 0)
    by_hour = {f"{hour:02d}": 0 for hour in range(24)}
    errors = {}
    timestamps = []
    bad_lines = []

    for path in sorted(log_dir.glob("*.log")):
        previous_local = None
        second_pass = False

        for line_no, line in enumerate(
            read_log(path).splitlines(), start=1
        ):
            if not line.strip():
                continue

            try:
                stamp, level, message = parse_line(line)

                if stamp.tzinfo is None:
                    if path.stem not in server_timezones:
                        raise ValueError(
                            f"Не указан часовой пояс: {path.stem}"
                        )

                    zone = ZoneInfo(server_timezones[path.stem])

                    first = stamp.replace(tzinfo=zone, fold=0)
                    second = stamp.replace(tzinfo=zone, fold=1)

                    ambiguous = (
                        first.utcoffset() != second.utcoffset()
                    )

                    if not ambiguous:
                        second_pass = False
                    elif previous_local is not None and stamp < previous_local:
                        second_pass = True

                    previous_local = stamp

                    stamp = stamp.replace(
                        tzinfo=zone,
                        fold=int(second_pass)
                    )

                instant = stamp.astimezone(timezone.utc)

            except ValueError as exc:
                bad_lines.append({
                    "file": path.name,
                    "line_no": line_no,
                    "reason": str(exc)
                })

                print(f"{path.name}:{line_no}: {exc}")
                continue

            timestamps.append(instant)
            levels[level] += 1

            if level == "ERROR":
                hour = instant.astimezone(MSK).strftime("%H")
                by_hour[hour] += 1

                template = re.sub(r"\d+", "<N>", message)
                errors[template] = errors.get(template, 0) + 1

    top = sorted(
        errors.items(),
        key=lambda item: (-item[1], item[0])
    )[:5]

    timestamps.sort()

    longest_gap = {
        "start": None,
        "end": None,
        "seconds": 0
    }

    if len(timestamps) >= 2:
        best_start = timestamps[0]
        best_end = timestamps[1]

        for start, end in zip(timestamps, timestamps[1:]):
            if end - start > best_end - best_start:
                best_start = start
                best_end = end

        longest_gap = {
            "start": best_start.astimezone(MSK).isoformat(),
            "end": best_end.astimezone(MSK).isoformat(),
            "seconds": int(
                (best_end - best_start).total_seconds()
            )
        }

    return {
        "levels": levels,
        "errors_by_hour_msk": by_hour,
        "top_errors": [
            [template, count] for template, count in top
        ],
        "longest_gap": longest_gap,
        "bad_lines": bad_lines
    }


def format_report(report):
    lines = [
        "АНАЛИЗ СЕРВЕРНЫХ ЛОГОВ",
        "",
        "Уровни сообщений:"
    ]

    for level, count in report["levels"].items():
        lines.append(f"{level}: {count}")

    lines += ["", "Ошибки по часам (МСК):"]

    for hour, count in report["errors_by_hour_msk"].items():
        lines.append(f"{hour}:00 - {count}")

    lines += ["", "Топ-5 ошибок:"]

    for template, count in report["top_errors"]:
        lines.append(f"{count} | {template}")

    gap = report["longest_gap"]

    lines += ["", "Самый длинный простой (МСК):"]

    if gap["start"] is None:
        lines.append("Недостаточно событий")
    else:
        lines.append(f"Начало: {gap['start']}")
        lines.append(f"Конец: {gap['end']}")
        lines.append(f"Длительность: {gap['seconds']} с")

    lines += [
        "",
        f"Нераспознанные строки: {len(report['bad_lines'])}"
    ]

    for bad in report["bad_lines"]:
        lines.append(
            f"{bad['file']}:{bad['line_no']} - {bad['reason']}"
        )

    return "\n".join(lines) + "\n"


def main():
    log_dir = BASE / "logs"

    if not log_dir.is_dir() or not list(log_dir.glob("*.log")):
        raise SystemExit("Папка с логами не найдена или пуста")

    report = analyze(log_dir, SERVER_TIMEZONES)

    (BASE / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    (BASE / "report.txt").write_text(
        format_report(report),
        encoding="utf-8"
    )

    print("Готово: report.json и report.txt")


if __name__ == "__main__":
    main()
