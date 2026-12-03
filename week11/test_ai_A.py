import csv

import pytest


MIN_SCORE = 0
MAX_SCORE = 100


def load_scores(path):
	"""성적 CSV를 읽어 (유효한 목록, 건너뛴 줄 기록) 을 돌려준다."""
	kept = []
	skipped = []

	with open(path, "r", encoding="utf-8-sig", newline="") as f:
		reader = csv.reader(f)
		for line_no, row in enumerate(reader, start=1):
			if line_no == 1:
				continue
			if not row:
				continue

			original = ",".join(row)

			if len(row) != 2:
				skipped.append((line_no, original, "열 개수가 2가 아님"))
				continue

			name = row[0].strip()
			raw = row[1].strip()

			if name == "":
				skipped.append((line_no, original, "이름이 비어 있음"))
				continue
			if raw == "":
				skipped.append((line_no, original, "점수가 비어 있음"))
				continue

			try:
				score = int(raw)
			except ValueError:
				skipped.append((line_no, original, "점수가 정수가 아님"))
				continue

			if score < MIN_SCORE or score > MAX_SCORE:
				skipped.append((line_no, original, "점수가 0~100 밖"))
				continue

			kept.append((name, score))

	return kept, skipped


def make_csv(tmp_path, content):
	path = tmp_path / "scores.csv"
	path.write_text(content, encoding="utf-8")
	return path


def test_load_scores_keeps_valid_rows_and_skips_header(tmp_path):
	path = make_csv(tmp_path, "이름,점수\n홍길동,85\n 김철수 , 0 \n이영희,100\n")

	kept, skipped = load_scores(path)

	assert kept == [("홍길동", 85), ("김철수", 0), ("이영희", 100)]
	assert skipped == []


@pytest.mark.parametrize(
	("row", "reason"),
	[
		("홍길동", "열 개수가 2가 아님"),
		("홍길동,85,추가", "열 개수가 2가 아님"),
		(",80", "이름이 비어 있음"),
		("홍길동,", "점수가 비어 있음"),
		("홍길동,80.5", "점수가 정수가 아님"),
		("홍길동,-1", "점수가 0~100 밖"),
		("홍길동,101", "점수가 0~100 밖"),
	],
)
def test_load_scores_records_invalid_rows(tmp_path, row, reason):
	path = make_csv(tmp_path, f"이름,점수\n{row}\n")

	kept, skipped = load_scores(path)

	assert kept == []
	assert skipped == [(2, row, reason)]


def test_load_scores_ignores_blank_lines_and_preserves_line_numbers(tmp_path):
	path = make_csv(tmp_path, "이름,점수\n\n홍길동,abc\n\n김철수,90\n")

	kept, skipped = load_scores(path)

	assert kept == [("김철수", 90)]
	assert skipped == [(3, "홍길동,abc", "점수가 정수가 아님")]


def test_load_scores_supports_utf8_bom(tmp_path):
	path = tmp_path / "scores.csv"
	path.write_bytes("\ufeff이름,점수\n홍길동,70\n".encode("utf-8"))

	assert load_scores(path) == ([("홍길동", 70)], [])


def test_load_scores_raises_for_missing_file(tmp_path):
	with pytest.raises(FileNotFoundError):
		load_scores(tmp_path / "missing.csv")
s