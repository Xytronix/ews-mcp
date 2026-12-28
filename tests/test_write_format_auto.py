"""Outgoing bodies without an explicit body_format reach the mail client as HTML."""
import pytest

from src.body_format import compose_body, resolve_write_format


@pytest.mark.parametrize("body, expected", [
    ("Hi **Bob**", "markdown"),
    ("plain text, 3 < 5", "markdown"),
    ("Use `<div>` here", "markdown"),
    ("```\n<p>sample</p>\n```", "markdown"),
    ("| a |\n|---|\n| x<br>y |", "markdown"),
    ("<p>Hi **Bob**</p>", "html"),
    ("Hello<br>\nBob", "html"),
    ("<!DOCTYPE html><html></html>", "html"),
])
def test_auto_detects_html_bodies(body, expected):
    assert resolve_write_format(None, body) == expected


def test_explicit_format_wins_and_unknown_is_rejected():
    assert resolve_write_format("markdown", "<p>x</p>") == "markdown"
    assert resolve_write_format("html", "**x**") == "html"
    with pytest.raises(ValueError):
        resolve_write_format("rtf", "x")


def test_html_body_is_untouched():
    body = "<div>\n    <p>a_b_c **x**</p>\n</div>"
    assert compose_body(body, "auto")[0] == body


def test_list_directly_under_text_and_nested_by_two_spaces():
    html = compose_body("Items:\n- **a**\n- b\n  - nested", "auto")[0]
    assert "<p>Items:</p>" in html
    assert "<strong>a</strong>" in html
    assert html.count("<ul>") == 2


def test_signature_separator_and_line_breaks():
    html = compose_body("Best\n-- \nAlex", "auto")[0]
    assert "<h2>" not in html
    assert html.count("<br") == 2


def test_table_and_strikethrough():
    html = compose_body("| a | b |\n|---|---|\n| 1 | ~~2~~ |", "auto")[0]
    assert "<table>" in html and "<s>2</s>" in html
