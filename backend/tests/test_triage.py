import pytest

from app.seed_data import HELD_OUT, TRAINING, CATEGORIES
from app.triage import ModelTriager, RulesTriager, guess_priority


def accuracy(triager, rows):
    return sum(1 for t, b, c in rows if triager.categorise(t, b) == c) / len(rows)


def test_the_labelled_data_is_balanced_and_does_not_overlap():
    assert len(TRAINING) == 50 and len(HELD_OUT) == 25
    train_titles = {t for t, _, _ in TRAINING}
    held_titles = {t for t, _, _ in HELD_OUT}
    assert not (train_titles & held_titles), "a held out ticket also appears in training"


def test_rules_beat_guessing():
    # Five categories, so random guessing would score about 20 percent.
    assert accuracy(RulesTriager(), HELD_OUT) > 0.5


def test_rules_only_answer_with_known_categories():
    allowed = set(CATEGORIES) | {"unsorted"}
    triager = RulesTriager()
    assert all(triager.categorise(t, b) in allowed for t, b, _ in HELD_OUT)


def test_rules_say_unsorted_rather_than_guessing_wildly():
    assert RulesTriager().categorise("zzz", "qqq") == "unsorted"


def test_the_model_learns_its_training_set():
    assert accuracy(ModelTriager(), TRAINING) > 0.95


def test_the_model_does_worse_on_tickets_it_has_not_seen():
    """The gap between these two numbers is the point of Option D."""
    triager = ModelTriager()
    seen = accuracy(triager, TRAINING)
    unseen = accuracy(triager, HELD_OUT)
    assert unseen < seen, "no gap at all would mean something is wrong with the split"


@pytest.mark.parametrize("title,body,category,expected", [
    ("Cannot log in", "locked out", "access", "high"),
    ("Please add dark mode", "", "feature", "low"),
    ("How do I archive", "", "howto", "low"),
])
def test_priority_rules(title, body, category, expected):
    assert guess_priority(title, body, category) == expected
