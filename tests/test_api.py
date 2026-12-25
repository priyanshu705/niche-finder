"""API tests for /api/chat and /api/report, and for the files the server gives out."""
import http.client
from urllib.parse import urlparse

import pytest
import requests

START = {"role": "user", "text": "START"}


def chat(base_url, messages, **extra):
    return requests.post(f"{base_url}/api/chat", json={"messages": messages, **extra}, timeout=10)


def report(base_url, messages):
    return requests.post(f"{base_url}/api/report", json={"messages": messages}, timeout=10)


def interview(answers):
    messages = [START]
    for i in range(answers):
        messages += [{"role": "model", "text": f"Question {i}"}, {"role": "user", "text": f"Answer {i}"}]
    return messages


def test_first_message_is_a_question(base_url):
    r = chat(base_url, [START])
    assert r.status_code == 200
    assert r.json()["reply"].endswith("?")
    assert r.json()["done"] is False


def test_interview_ends_and_hides_the_end_marker(base_url):
    body = chat(base_url, interview(5)).json()
    assert body["done"] is True
    assert "[[DONE]]" not in body["reply"]


def test_interview_stops_after_16_questions(base_url):
    assert chat(base_url, interview(16)).json() == {"reply": "", "done": True}


def test_report_ranks_niches_by_weighted_score(base_url):
    r = report(base_url, interview(3))
    assert r.status_code == 200
    data = r.json()["report"]
    totals = [n["total"] for n in data["niches"]]
    assert len(totals) == 3
    assert totals == sorted(totals, reverse=True)
    for niche in data["niches"]:
        expected = sum(niche["scores"][k] * w for k, w in data["weights"].items())
        assert niche["total"] == pytest.approx(expected, abs=0.01)


@pytest.mark.parametrize("answers", [0, 1, 2])
def test_report_needs_at_least_three_answers(base_url, answers):
    r = report(base_url, interview(answers))
    assert r.status_code == 400
    assert "Not enough" in r.json()["error"]


@pytest.mark.parametrize("path", ["/api/chat", "/api/report"])
def test_get_is_not_allowed(base_url, path):
    assert requests.get(base_url + path, timeout=10).status_code == 405


@pytest.mark.parametrize("messages", [None, "text", {}, [None], [None, START], [{}], ["text"]])
def test_wrong_message_types_do_not_break_the_chat(base_url, messages):
    """Found by testing: [null] used to give a 500 with a JavaScript error text."""
    assert chat(base_url, messages).status_code == 200


def test_body_that_is_not_json(base_url):
    r = requests.post(f"{base_url}/api/report", data="not json", timeout=10)
    assert r.status_code == 400


@pytest.mark.parametrize("path", ["/", "/index.html", "/app.js"])
def test_pages_are_served(base_url, path):
    assert requests.get(base_url + path, timeout=10).status_code == 200


@pytest.mark.parametrize("path", ["/.", "/missing.html", "/../package.json", "/../publicity", "/constructor"])
def test_other_paths_give_404_and_the_server_stays_up(base_url, path):
    """Found by testing: a folder path used to stop the local server."""
    connection = http.client.HTTPConnection(urlparse(base_url).netloc, timeout=10)  # requests would clean "/../"
    connection.request("GET", path)
    assert connection.getresponse().status == 404
    connection.close()
    assert requests.get(base_url, timeout=10).status_code == 200
