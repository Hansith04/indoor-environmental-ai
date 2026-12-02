"""Synthetic paired editor tests; no real labels, snapshots or provider requests."""
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import edit_phase4_review as editor


def row(q="synthetic", condition="full"):
    return dict.fromkeys(editor.FIELDS, "") | {
        "question_id": q, "condition": condition, "decision": "pending",
        "request": '{"intent":"guideline"}', "reference_details": "{}",
    }


def approved(r):
    return r | dict(decision="approved", reviewer="Synthetic reviewer",
                    review_date="2024-01-01", review_notes="Synthetic only")


def inputs(monkeypatch, *answers):
    it = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt: next(it))


def fixture_file(tmp_path, monkeypatch, rows):
    path = tmp_path / "synthetic.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=editor.FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    monkeypatch.setattr(editor, "PATH", path)
    return path


def test_group_order_and_completed_exclusion():
    rows = [row("a", "reduced"), row("b"), row("a"), row("b", "reduced")]
    rows[1], rows[3] = approved(rows[1]), approved(rows[3])
    assert editor.pending_pairs(rows) == [[rows[2], rows[0]]]
    assert editor.pending_pairs(rows, "b") == []


@pytest.mark.parametrize("conditions", [("full",), ("full", "full")])
def test_malformed_pair_rejected(conditions):
    with pytest.raises(ValueError):
        editor.pending_pairs([row(condition=c) for c in conditions])


@pytest.mark.parametrize("answers", [("3",), ("invalid",), ("4",), ("1", "no"), ("1", "yes", "")])
def test_no_implicit_approval(monkeypatch, answers):
    r = row()
    inputs(monkeypatch, *answers)
    assert editor.ask_decision(r, "Synthetic reviewer") is None
    assert r["decision"] == "pending"


@pytest.mark.parametrize("answers", [("q",), ("1", "q"), ("1", "yes", "q")])
def test_quit_no_decision(monkeypatch, answers):
    inputs(monkeypatch, *answers)
    assert editor.ask_decision(row(), "Synthetic reviewer") == "quit"


def test_separate_decisions_and_backup(tmp_path, monkeypatch):
    rows = [row(), row(condition="reduced")]
    expected = [r.copy() for r in rows]
    path = fixture_file(tmp_path, monkeypatch, rows)
    before = path.read_bytes()
    inputs(monkeypatch, "1", "yes", "Synthetic full check", "2", "Synthetic reduced discrepancy")
    editor.review_session(rows, expected, before, editor.pending_pairs(rows), "Synthetic reviewer", paired=True)
    saved = editor.read_rows(path)
    assert editor.review_status(expected, saved) == {"approved": 1, "needs_correction": 1}
    assert saved[0]["review_notes"] != saved[1]["review_notes"]
    assert len(list(tmp_path.glob("review-backup-*.csv"))) == 2


def test_existing_approval_preserved_and_quit(tmp_path, monkeypatch):
    rows = [approved(row()), row(condition="reduced")]
    expected = [row(), row(condition="reduced")]
    path = fixture_file(tmp_path, monkeypatch, rows)
    before = path.read_bytes()
    inputs(monkeypatch, "q")
    editor.review_session(rows, expected, before, editor.pending_pairs(rows), "Other reviewer", paired=True)
    assert path.read_bytes() == before


def test_quit_after_first_save(tmp_path, monkeypatch):
    rows = [row(), row(condition="reduced")]
    expected = [r.copy() for r in rows]
    path = fixture_file(tmp_path, monkeypatch, rows)
    inputs(monkeypatch, "1", "yes", "Synthetic full check", "q")
    editor.review_session(rows, expected, path.read_bytes(), editor.pending_pairs(rows), "Synthetic reviewer", paired=True)
    assert editor.review_status(expected, editor.read_rows(path)) == {"approved": 1, "pending": 1}


def test_changed_fixed_field_cannot_save(tmp_path, monkeypatch):
    rows = [row(), row(condition="reduced")]
    expected = [r.copy() for r in rows]
    path = fixture_file(tmp_path, monkeypatch, rows)
    before = path.read_bytes()
    rows[0]["reference_details"] = "changed"
    with pytest.raises(ValueError):
        editor.save_review(path, expected, rows, before)
    assert path.read_bytes() == before


def test_concurrent_change_rejected(tmp_path, monkeypatch):
    rows = [row(), row(condition="reduced")]
    path = fixture_file(tmp_path, monkeypatch, rows)
    before = path.read_bytes()
    path.write_bytes(before + b"\n")
    with pytest.raises(ValueError):
        editor.save_review(path, rows, rows, before)
    assert path.read_bytes() == before + b"\n"
