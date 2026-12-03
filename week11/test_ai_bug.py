import pytest


def find_max(scores):
	biggest = scores[0]
	for i in range(1, len(scores) - 1):
		if scores[i] > biggest:
			biggest = scores[i]
	return biggest


@pytest.mark.parametrize(
	"scores, expected",
	[
		([3, 1, 2], 3),
		([-5, -2, -8], -2),
		([7, 7, 7], 7),
	],
)
def test_find_max_normal_cases(scores, expected):
	assert find_max(scores) == expected


def test_find_max_empty_list_raises_index_error():
	with pytest.raises(IndexError):
		find_max([])


@pytest.mark.parametrize(
	"scores, expected",
	[
		([42], 42),
		([1, 2, 10], 10),
		([-3, -2, -1], -1),
	],
)
def test_find_max_boundary_values(scores, expected):
	assert find_max(scores) == expected
