simport pytest

from ai_B import load_scores


def write_scores(tmp_path, content):
	path = tmp_path / "scores.csv"
	path.write_text(content, encoding="utf-8")
	return path


def test_load_scores_returns_valid_rows_and_skips_header(tmp_path):
	path = write_scores(tmp_path, "name,score\nAlice,90\nBob,75\n")

	valid, skipped = load_scores(path)

	assert valid == [("Alice", 90), ("Bob", 75)]
	assert skipped == []


@pytest.mark.parametrize("score", ["0", "100"])
def test_load_scores_accepts_boundary_scores(tmp_path, score):
	path = write_scores(tmp_path, f"name,score\nBoundary,{score}\n")

	valid, skipped = load_scores(path)

	assert valid == [("Boundary", int(score))]
	assert skipped == []


def test_load_scores_skips_invalid_rows_and_records_line_details(tmp_path):
	path = write_scores(
		tmp_path,
		"name,score\n"
		"Valid,80\n"
		"TooFewColumns\n"
		"TooMany,90,extra\n"
		",50\n"
		"NoScore,\n"
		"NotNumber,abc\n"
		"TooHigh,101\n"
		"TooLow,-1\n",
	)

	valid, skipped = load_scores(path)

	assert valid == [("Valid", 80)]
	assert [row[0] for row in skipped] == [3, 4, 5, 6, 7, 8, 9]
	assert [row[1] for row in skipped] == [
		"TooFewColumns\n",
		"TooMany,90,extra\n",
		",50\n",
		"NoScore,\n",
		"NotNumber,abc\n",
		"TooHigh,101\n",
		"TooLow,-1\n",
	]
	assert all(row[2] for row in skipped)


def test_load_scores_skips_duplicate_names(tmp_path):
	path = write_scores(tmp_path, "name,score\nAlice,80\nAlice,95\nBob,70\n")

	valid, skipped = load_scores(path)

	assert valid == [("Alice", 80), ("Bob", 70)]
	assert len(skipped) == 1
	assert skipped[0][0] == 3
	assert skipped[0][1] == "Alice,95\n"
	assert skipped[0][2]


@pytest.mark.parametrize("content", ["", "name,score\n"])
def test_load_scores_empty_or_header_only_file_returns_empty_lists(tmp_path, content):
	path = write_scores(tmp_path, content)

	valid, skipped = load_scores(path)

	assert valid == []
	assert skipped == []


def test_load_scores_raises_for_missing_file(tmp_path):
	with pytest.raises(FileNotFoundError):
		load_scores(tmp_path / "does-not-exist.csv")
