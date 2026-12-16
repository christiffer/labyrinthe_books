"""The suggest page (#564): /contribute/suggest, the editor the site's
"Suggest an edit" links open. Signed in with the fake Google, filed through
the fake GitHub App (test_contribute_mcp.py); the books' sources are the
fixture's, and every person and wording here is made up."""

import json
import re
import time
from html import unescape
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from starlette.testclient import TestClient

from labyrinthe_chat import requests as rq
from labyrinthe_chat.contribute import accounts
from labyrinthe_chat.contribute.preview import render
from labyrinthe_chat.contribute.suggest import ref_of
from labyrinthe_chat.contribute.web import create_contribute_app
from test_contribute import CHECKER, csrf_of, post
from test_contribute_mcp import PUBLIC, FakeGitHub, config, ready, sign_in_google

EDITION = "v99.01.1"
SPARK = "/contribute/suggest?ref=test-grimoire:spark-touch&edition=" + EDITION


@pytest.fixture
def fake():
    return FakeGitHub()


@pytest.fixture
def index():
    from labyrinthe_chat.index import RulesIndex
    from test_contribute import FIXTURE

    return RulesIndex.load(FIXTURE)


def make_app(index, fake, tmp_path, **kw):
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
    return create_contribute_app(index, config(tmp_path, **kw), CHECKER, http)


@pytest.fixture
def app(index, fake, tmp_path):
    return make_app(index, fake, tmp_path)


@pytest.fixture
def client(app):
    with TestClient(app, base_url=PUBLIC) as c:
        yield c


@pytest.fixture
def signed_in(client, fake):
    ready(client, fake)
    return client


def form_of(page: str, action: str) -> dict[str, str]:
    """The fields of the page's form that posts to `action`, as a browser
    sends them unchanged."""
    m = re.search(rf'<form method="post" action="{re.escape(action)}"[^>]*>(.*?)</form>', page, re.S)
    assert m, f"no form for {action}"
    body = m.group(1)
    fields = {}
    for name, value in re.findall(r'<input type="(?:hidden|text)"[^>]*?name="([^"]+)"[^>]*?value="([^"]*)"', body):
        fields[name] = unescape(value)
    for name, value in re.findall(r'<textarea[^>]*name="([^"]+)"[^>]*>\n?(.*?)</textarea>', body, re.S):
        fields[name] = unescape(value)
    return fields


def check(client, url, **changes):
    page = client.get(url)
    assert page.status_code == 200, page.text
    fields = {**form_of(page.text, "/contribute/suggest/check"), **changes}
    return client.post("/contribute/suggest/check", data=fields, follow_redirects=False)


def send(client, page_text):
    fields = form_of(page_text, "/contribute/suggest/send")
    return client.post("/contribute/suggest/send", data=fields, follow_redirects=False)


# --- signing in ---------------------------------------------------------------------


def test_signed_out_signs_in_and_comes_back(client, fake):
    r = client.get(SPARK, follow_redirects=False)
    assert r.status_code == 303
    target = urlsplit(r.headers["location"])
    assert target.path == "/contribute/signin"
    back = parse_qs(target.query)["next"][0]
    assert back == SPARK.replace(":", "%3A")
    # A new account chooses its name and agrees the terms first, then comes back.
    r = sign_in_google(client, fake, back)
    assert r.status_code == 303
    account_page = r.headers["location"]
    assert account_page.startswith("/contribute/account?") and parse_qs(urlsplit(account_page).query)["next"] == [back]
    assert post(client, "/contribute/account/name", {"name": "Cass of the Downs", "next": back}).status_code == 303
    r = client.get(back)
    assert r.status_code == 200 and "Spark (Touch)" in r.text


def test_a_signed_in_account_without_terms_is_told_where_to_agree(client, fake):
    sign_in_google(client, fake, "/contribute/account")
    r = client.get(SPARK)
    assert r.status_code == 200
    assert "Before you can send, choose the name you are credited by and agree the current contribution terms" in r.text
    assert "/contribute/account?next=" in r.text
    # The editor is there meanwhile, but Check offers no Send.
    r = check(client, SPARK, **{"text-1": "Makes a tiny spark. See [Frobnicate](#frobnicate)."})
    assert r.status_code == 200
    box = re.search(r'<div id="send">(.*?)</div>', r.text, re.S).group(1)
    # A link to the account page that comes back, not a bare address.
    assert "Before you can send, choose the name you are credited by" in box
    assert re.search(r'<a href="/contribute/account\?next=[^"]+">your account page</a>', box)
    assert "http" not in box
    assert 'action="/contribute/suggest/send"' not in r.text


def test_no_ref_and_unknown_ref(signed_in):
    r = signed_in.get("/contribute/suggest")
    assert r.status_code == 400 and "No passage is named" in r.text
    r = signed_in.get("/contribute/suggest?ref=test-grimoire:nowhere")
    assert r.status_code == 404
    assert "There is no passage “test-grimoire:nowhere” in edition v99.01.1" in r.text
    assert "https://example.org/books/" in r.text


def test_a_link_cant_put_its_own_words_on_the_page(signed_in):
    r = signed_in.get("/contribute/suggest?ref=test-grimoire:spark-touch&edition=v1+-+your+account+is+locked")
    assert "You came from another edition of the books, and this is edition v99.01.1" in r.text
    assert "locked" not in r.text
    # Checked again, it stays "another edition".
    r = check(signed_in, "/contribute/suggest?ref=test-grimoire:spark-touch&edition=email+us", **{"text-1": "A spark."})
    assert "You came from another edition" in r.text and "email us" not in r.text
    # A local build's edition (git describe) is an edition, not other words.
    r = signed_in.get("/contribute/suggest?ref=test-grimoire:spark-touch&edition=v26.12.3-14-gf965c28f-dirty")
    assert "You came from edition v26.12.3-14-gf965c28f-dirty" in r.text
    r = signed_in.get("/contribute/suggest?ref=test-grimoire:spark-touch&edition=v26.12.3-email-us")
    assert "You came from another edition" in r.text and "email" not in r.text
    long = "test-grimoire:" + "a" * 70 + "-your-account-is-locked-email-us"
    r = signed_in.get(f"/contribute/suggest?ref={long}")
    assert r.status_code == 404 and "a" * 60 + "…" in r.text and "email-us" not in r.text


# --- the editor ---------------------------------------------------------------------


def test_editor_shows_each_part(signed_in):
    r = signed_in.get(SPARK)
    assert r.status_code == 200
    text = r.text
    assert "<strong>Spark (Touch)</strong>, The Test Grimoire, edition v99.01.1" in text
    # A value as a one-line box, prose as a box with Bold and Italic, a number typed.
    assert re.search(r'<label for="text-0">Range</label><input type="text" id="text-0" name="text-0" value="Touch"', text)
    assert re.search(r'<textarea id="text-1" name="text-1"[^>]*data-marks="Description">\nMakes a small spark', text)
    assert 'inputmode="numeric" pattern="[\\-+]?[0-9]+"' in text and "A whole number." in text
    # The preview, as the site shows it.
    assert '<div class="preview" id="preview-1"><p>Makes a small spark. See <span class="ref">Frobnicate</span>.</p></div>' in text
    assert "Report a problem" in text
    assert "edition" in text and "You came from edition" not in text


def test_the_page_allows_its_own_script_only(signed_in):
    r = signed_in.get(SPARK)
    csp = r.headers["content-security-policy"]
    assert "script-src 'self'" in csp and "connect-src 'self'" in csp and "frame-ancestors 'none'" in csp
    assert "unsafe" not in csp and "http" not in csp
    assert '<script' not in r.text or 'src="/contribute/suggest.js"' in r.text
    js = signed_in.get("/contribute/suggest.js")
    assert js.status_code == 200 and js.headers["content-type"].startswith("text/javascript")
    assert "fetch(form.dataset.preview" in js.text and "http" not in js.text.replace("// Without", "")
    css = signed_in.get("/contribute/suggest.css")
    assert css.status_code == 200 and css.headers["content-type"].startswith("text/css")
    # Other pages still allow no script at all.
    assert "script-src" not in signed_in.get("/contribute/account").headers["content-security-policy"]


def test_the_script_is_loaded(signed_in):
    assert '<script src="/contribute/suggest.js" defer></script>' in signed_in.get(SPARK).text


def test_another_edition_asks_to_make_sure(signed_in):
    r = signed_in.get("/contribute/suggest?ref=test-grimoire:spark-touch&edition=v98.12.1")
    assert "You came from edition v98.12.1 of the books, and this is edition v99.01.1" in r.text
    assert "make sure “Spark (Touch)” in The Test Grimoire is the passage you meant" in r.text


def test_a_repeated_title_resolves_by_its_alias(signed_in):
    r = signed_in.get("/contribute/suggest?ref=test-grimoire:life-points~2")
    assert r.status_code == 200
    assert "<strong>Life Points</strong>" in r.text and ">\nWarlocks have more.</textarea>" in r.text


def test_renameable_heading_has_a_box(signed_in):
    r = signed_in.get("/contribute/suggest?ref=test-handbook:life-points")
    assert re.search(r'<input type="text" id="heading-0" name="heading-0" value="Life Points"', r.text)


@pytest.mark.parametrize(
    "ref, why",
    [
        ("test-grimoire:spells", "set into the layout of the book"),
        # Not set into the layout: it has no parts.
        ("test-grimoire:grey-spells", "This passage has no wording of its own that can be changed here."),
    ],
)
def test_passages_that_cant_be_changed_offer_only_a_report(signed_in, ref, why):
    r = signed_in.get(f"/contribute/suggest?ref={ref}")
    assert r.status_code == 200
    assert why in r.text
    if "layout" not in why:
        assert "layout" not in r.text
    assert 'action="/contribute/suggest/check"' not in r.text
    assert '<details class="report" open>' in r.text
    # No editor, so no script.
    assert "script-src" not in r.headers["content-security-policy"]


# --- checking and sending a suggestion --------------------------------------------------


def test_check_shows_the_change_then_send_files_it(signed_in, fake, app):
    r = check(signed_in, SPARK, **{"text-1": "Makes a **tiny** spark. See [Frobnicate](#frobnicate).", "note": "It is tiny."})
    assert r.status_code == 200, r.text
    text = r.text
    assert "<h2>Your change</h2><h3>Description</h3>" in text
    assert '<span class="del"><span class="visually-hidden">Removed: </span>Makes a small spark.' in text
    assert '<span class="ins"><span class="visually-hidden">Added: </span>Makes a **tiny** spark.' in text
    assert "<p>Makes a <strong>tiny</strong> spark." in text
    assert "It is published at once on the rules committee&#x27;s public list, under your chosen name (Bea of the Fens)." in text
    # The boxes keep what was written.
    assert "Makes a **tiny** spark" in form_of(text, "/contribute/suggest/check")["text-1"]
    r = send(signed_in, text)
    assert r.status_code == 200, r.text
    assert "Your suggestion is sent to the rules committee" in r.text
    assert 'href="https://github.test/example/rulebooks/issues/100">Follow it on the rules committee’s public list</a>' in r.text
    assert 'href="https://example.org/books/test-grimoire/spells.html#spark-touch"' in r.text
    issue = fake.issues[-1]
    assert "suggestion" in issue["labels"] and "book: test-grimoire" in issue["labels"]
    filed = rq.parse(issue["body"])
    assert filed.source == "site" and filed.credit == "Bea of the Fens" and filed.note == "It is tiny."
    assert filed.ref == "test-grimoire:spark-touch" and filed.changes[0].field == "description"
    assert "**tiny**" in filed.changes[0].after
    # Sent once: the draft is gone.
    again = send(signed_in, text)
    assert again.status_code == 404 and "expired or was sent already" in again.text
    assert len(fake.issues) == 1


def test_values_and_numbers(signed_in, fake):
    r = check(signed_in, SPARK, **{"text-0": "Short", "text-2": "2"})
    assert r.status_code == 200, r.text
    assert "<h3>Range</h3>" in r.text and "<h3>Level</h3>" in r.text
    assert send(signed_in, r.text).status_code == 200
    changes = {c.field: c.after for c in rq.parse(fake.issues[-1]["body"]).changes}
    assert changes == {"stats.Range": "Short", "stats.Level": "2"}


def test_a_number_that_isnt_one_is_refused_in_plain_words(signed_in):
    r = check(signed_in, SPARK, **{"text-2": "one"})
    assert r.status_code == 400
    assert "“Level” is a whole number, so its new value must be a whole number too" in unescape(r.text)
    assert 'action="/contribute/suggest/send"' not in r.text


def test_markdown_trap_is_an_error_with_the_fix(signed_in):
    r = check(signed_in, SPARK, **{"text-1": "Makes a small spark.\n+ 1 NAC. See [Frobnicate](#frobnicate)."})
    assert r.status_code == 400
    page = unescape(r.text)
    assert "It can't be sent until this is fixed:" in page
    assert "\\+ 1 NAC" in page
    assert 'action="/contribute/suggest/send"' not in r.text


def test_nothing_changed(signed_in):
    r = check(signed_in, SPARK)
    assert r.status_code == 400
    assert "doesn't change anything" in unescape(r.text)


def test_renaming_a_heading_points_out_what_points_to_it(signed_in, fake):
    url = "/contribute/suggest?ref=test-handbook:life-points"
    r = check(signed_in, url, **{"heading-0": "Hit Points"})
    assert r.status_code == 200, r.text
    page = unescape(r.text)
    assert "Heading: “Life Points” becomes “Hit Points”." in page
    assert "Pointed out (this goes with your suggestion" in page and "Mending" in page
    assert send(signed_in, r.text).status_code == 200
    filed = rq.parse(fake.issues[-1]["body"])
    assert filed.changes[0].heading_after == "Hit Points" and filed.warnings


def test_glossary_term_is_pointed_out(signed_in):
    r = check(signed_in, "/contribute/suggest?ref=test-handbook:wombats", **{"text-0": "Wombles are counted, never estimated."})
    assert r.status_code == 200, r.text
    assert "wombat" in unescape(r.text).split("Pointed out", 1)[1]


def test_send_is_refused_over_the_limit(signed_in, app, fake):
    app.contribute.filer.limits = accounts.Limits(per_account=1, per_new_account=1)
    r = check(signed_in, SPARK, **{"text-0": "Short"})
    assert send(signed_in, r.text).status_code == 200
    # The page says so at once, and Check offers no Send.
    r = signed_in.get(SPARK)
    assert "You can send again from" in r.text
    r = check(signed_in, SPARK, **{"text-0": "Shorter"})
    assert "You can send again from" in r.text and 'action="/contribute/suggest/send"' not in r.text


def test_suspended_account_sees_why_and_no_form(signed_in, app):
    db = app.contribute.db
    account_id = db.one("SELECT id FROM accounts")["id"]
    page = signed_in.get(SPARK).text  # before the suspension
    accounts.suspend(db, account_id, "Too many at once.")
    r = signed_in.get(SPARK)
    assert r.status_code == 403
    assert "This account is suspended: Too many at once." in r.text and "<form" not in r.text
    fields = form_of(page, "/contribute/suggest/check")
    r = signed_in.post("/contribute/suggest/check", data={**fields, "text-0": "Short"})
    assert r.status_code == 403 and "suspended" in r.text


def test_a_draft_suspended_before_sending_is_refused(signed_in, app, fake):
    r = check(signed_in, SPARK, **{"text-0": "Short"})
    accounts.suspend(app.contribute.db, app.contribute.db.one("SELECT id FROM accounts")["id"], "Paused.")
    s = send(signed_in, r.text)
    assert s.status_code == 400 and "This account is suspended: Paused." in s.text
    assert fake.issues == []


def test_not_open_while_the_terms_are_a_draft(index, fake, tmp_path):
    app = make_app(index, fake, tmp_path, accepting=False)
    with TestClient(app, base_url=PUBLIC) as c:
        ready(c, fake)
        r = c.get(SPARK)
        assert "Contributing isn't open yet: the contribution terms are still a draft." in unescape(r.text)
        r = check(c, SPARK, **{"text-0": "Short"})
        assert 'action="/contribute/suggest/send"' not in r.text


def test_draft_terms_only_for_the_named_accounts(index, fake, tmp_path):
    app = make_app(index, fake, tmp_path, accepting=frozenset({"g-2001@example.test"}))
    with TestClient(app, base_url=PUBLIC) as c:
        ready(c, fake, name="Dee of the Dales", sub="g-3003")
        r = check(c, SPARK, **{"text-0": "Short"})
        assert "Contributing isn't open yet" in unescape(r.text) and 'action="/contribute/suggest/send"' not in r.text
        c.cookies.clear()
        ready(c, fake)  # g-2001, named
        r = check(c, SPARK, **{"text-0": "Short"})
        assert send(c, r.text).status_code == 200 and len(fake.issues) == 1


def test_github_refusing_keeps_the_draft(signed_in, fake):
    r = check(signed_in, SPARK, **{"text-0": "Short"})
    fake.fail_issues = 422
    s = send(signed_in, r.text)
    assert s.status_code == 409 and "Nothing was sent or counted" in s.text
    fake.fail_issues = None
    assert send(signed_in, r.text).status_code == 200


def test_another_accounts_draft_cant_be_sent(client, fake):
    ready(client, fake)
    r = check(client, SPARK, **{"text-0": "Short"})
    draft = form_of(r.text, "/contribute/suggest/send")["draft"]
    client.cookies.clear()
    ready(client, fake, name="Dee of the Dales", sub="g-3003")
    token = csrf_of(client.get(SPARK).text)
    s = client.post("/contribute/suggest/send", data={"csrf": token, "draft": draft})
    assert s.status_code == 404 and fake.issues == []


# --- CSRF --------------------------------------------------------------------------------


@pytest.mark.parametrize("path", ["check", "preview", "report", "send"])
def test_posts_need_the_csrf_token(signed_in, path):
    r = signed_in.post(f"/contribute/suggest/{path}", data={"ref": "test-grimoire:spark-touch", "draft": "x"})
    assert r.status_code == 403


def test_posts_from_another_site_are_refused(signed_in):
    fields = form_of(signed_in.get(SPARK).text, "/contribute/suggest/check")
    r = signed_in.post("/contribute/suggest/check", data={**fields, "text-0": "Short"}, headers={"origin": "https://evil.test"})
    assert r.status_code == 403


def test_signed_out_posts_are_refused(client):
    assert client.post("/contribute/suggest/check", data={"ref": "test-grimoire:spark-touch"}).status_code == 403


def test_a_part_too_long_is_refused_on_its_length_and_keeps_no_draft(signed_in, app):
    long = "Makes a small spark. " + "Words " * 1000
    before = len(app.contribute.drafts.items)
    r = check(signed_in, SPARK, **{"text-1": long})
    assert r.status_code == 400
    assert "grows by" in r.text and "too long to show" in r.text
    assert '<pre class="diff">' not in r.text and "Too long to preview" in r.text
    # A failed Check keeps no draft, and offers no Send.
    assert len(app.contribute.drafts.items) == before and 'id="send"' not in r.text
    fields = form_of(signed_in.get(SPARK).text, "/contribute/suggest/check")
    data = signed_in.post("/contribute/suggest/preview", data={**fields, "text-1": long}).json()
    assert "Too long to preview" in data["previews"]["1"] and "grows by" in unescape(data["results"])


def test_a_failed_check_keeps_no_draft(signed_in, app):
    before = len(app.contribute.drafts.items)
    r = check(signed_in, SPARK, **{"text-1": "A spark.\n# Big"})
    assert r.status_code == 400 and len(app.contribute.drafts.items) == before


def test_busy_checks_say_so(signed_in, app, monkeypatch):
    import threading

    from labyrinthe_chat.contribute import drafting

    monkeypatch.setattr(drafting, "CHECK_WAIT", 0.01)
    app.contribute.drafting.slots = threading.BoundedSemaphore(1)
    app.contribute.drafting.slots.acquire()
    r = check(signed_in, SPARK, **{"text-1": "A spark."})
    assert r.status_code == 503 and "The server is busy" in unescape(r.text)
    # What was written stays in the boxes.
    assert form_of(r.text, "/contribute/suggest/check")["text-1"] == "A spark."
    fields = form_of(signed_in.get(SPARK).text, "/contribute/suggest/check")
    assert signed_in.post("/contribute/suggest/preview", data={**fields, "text-1": "A spark."}).status_code == 503


def test_drafts_are_capped_by_size(monkeypatch):
    from labyrinthe_chat.contribute import filing

    monkeypatch.setattr(filing, "MAX_DRAFT_BYTES_PER_ACCOUNT", 25_000)
    monkeypatch.setattr(filing, "MAX_DRAFT_BYTES", 50_000)
    drafts = filing.Drafts()
    request = rq.Request(kind=rq.PROBLEM, ref="a:b", entry_title="B", book_title="A", url="", edition="v1", commit="0", source="chat")
    big = "x" * 10_000
    mine = [drafts.add(1, request, big, []) for _ in range(3)]
    # Three of 10,000 are over the account's 25,000: the oldest went.
    assert drafts.get(mine[0].id, 1) is None and all(drafts.get(d.id, 1) for d in mine[1:])
    theirs = [drafts.add(n, request, big, []) for n in (2, 3, 4, 5)]
    # And over the server's 50,000: the oldest went, whoever's.
    assert sum(d.size for d in drafts.items.values()) <= 50_000
    assert drafts.get(mine[1].id, 1) is None and drafts.get(theirs[-1].id, 5)


# --- the live preview ---------------------------------------------------------------------


def test_live_preview_checks_without_keeping_a_draft(signed_in, app):
    fields = form_of(signed_in.get(SPARK).text, "/contribute/suggest/check")
    before = len(app.contribute.drafts.items)
    r = signed_in.post("/contribute/suggest/preview", data={**fields, "text-1": "A *small* spark.\n# Big"})
    assert r.status_code == 200
    data = r.json()
    assert data["previews"]["1"] == "<p>A <em>small</em> spark.</p><h2>Big</h2>"
    assert "2" not in data["previews"]  # a number has no preview
    assert "It can't be sent until this is fixed:" in unescape(data["results"])
    assert len(app.contribute.drafts.items) == before
    r = signed_in.post("/contribute/suggest/preview", data=fields)
    assert r.json()["results"] == ""
    r = signed_in.post("/contribute/suggest/preview", data={**fields, "text-0": "Short"})
    assert "Press Check to send it." in r.json()["results"]


# --- reporting a problem ------------------------------------------------------------------


def report(client, url, description, also=""):
    page = client.get(url)
    fields = {**form_of(page.text, "/contribute/suggest/report"), "description": description, "also": also}
    return client.post("/contribute/suggest/report", data=fields)


def test_report_with_other_passages(signed_in, fake):
    also = "https://example.org/books/test-handbook/eyes.html#assassin-s-eye\ntest-grimoire:frobnicate\n"
    r = report(signed_in, "/contribute/suggest?ref=test-grimoire:assassin-s-eye", "The two books disagree on its range.", also)
    assert r.status_code == 200, r.text
    page = unescape(r.text)
    assert "Also about: “Assassin's Eye” (The Test Handbook); “Frobnicate” (The Test Grimoire)" in page
    assert '<details class="report" open>' in r.text
    s = send(signed_in, r.text)
    assert s.status_code == 200 and "Your report is sent" in s.text
    issue = fake.issues[-1]
    filed = rq.parse(issue["body"])
    assert filed.kind == rq.PROBLEM and filed.source == "site" and filed.note == "The two books disagree on its range."
    assert [p.ref for p in filed.also] == ["test-handbook:assassin-s-eye", "test-grimoire:frobnicate"]
    assert "problem report" in issue["labels"] and "book: test-handbook" in issue["labels"]


def test_report_on_a_layout_passage(signed_in, fake):
    r = report(signed_in, "/contribute/suggest?ref=test-grimoire:spells", "The heading is misspelt.")
    assert r.status_code == 200
    assert send(signed_in, r.text).status_code == 200
    assert rq.parse(fake.issues[-1]["body"]).ref == "test-grimoire:spells"


def test_report_also_box_is_counted_before_its_lines_are_read(signed_in, app, monkeypatch):
    looked_up = []
    resolve = app.contribute.index.resolve
    monkeypatch.setattr(app.contribute.index, "resolve", lambda ref: looked_up.append(ref) or resolve(ref))
    also = "\n".join(f"test-grimoire:nowhere-{i}" for i in range(rq.MAX_ALSO + 2))
    r = report(signed_in, SPARK, "Wrong.", also)
    assert r.status_code == 400 and f"at most {rq.MAX_ALSO} other passages" in r.text
    assert not [x for x in looked_up if "nowhere" in x]


def test_report_errors_are_plain(signed_in):
    r = report(signed_in, SPARK, "   ")
    assert r.status_code == 400 and "Say what is wrong: the description is empty." in r.text
    r = report(signed_in, SPARK, "Wrong.", "https://example.org/books/test-grimoire/spells.html#nowhere")
    assert r.status_code == 400 and "No passage “https://example.org/books/test-grimoire/spells.html#nowhere” in this edition" in r.text
    # What was written stays in the boxes.
    assert ">\nWrong.</textarea>" in r.text


@pytest.mark.parametrize(
    "line, ref",
    [
        ("https://example.org/books/test-grimoire/spells.html#spark-touch", "test-grimoire:spark-touch"),
        ("https://example.org/books/test-grimoire/spells.html#life-points~2", "test-grimoire:life-points~2"),
        ("  test-grimoire:frobnicate ", "test-grimoire:frobnicate"),
        ("Frobnicate", "Frobnicate"),
    ],
)
def test_ref_of(line, ref):
    assert ref_of(line) == ref


# --- the preview renderer ----------------------------------------------------------------


@pytest.mark.parametrize(
    "text, html",
    [
        ("Plain words.", "<p>Plain words.</p>"),
        ("Some **bold** and *italic* and __b__ and _i_.", "<p>Some <strong>bold</strong> and <em>italic</em> and <strong>b</strong> and <em>i</em>.</p>"),
        ("***both***", "<p><strong><em>both</em></strong></p>"),
        ("2 * 3 * 4 and snake_case_word", "<p>2 * 3 * 4 and snake_case_word</p>"),
        ("an *open mark", "<p>an *open mark</p>"),
        ("**a *b** c*", "<p><strong>a *b</strong> c*</p>"),
        ("\\+ 1 NAC and \\*not\\*", "<p>+ 1 NAC and *not*</p>"),
        ("one\ntwo", "<p>one\ntwo</p>"),
        ("one\\\ntwo", "<p>one<br>two</p>"),
        ("one\n\ntwo", "<p>one</p><p>two</p>"),
        ('<b>x</b> & "q" \'s', "<p>&lt;b&gt;x&lt;/b&gt; &amp; &quot;q&quot; &#x27;s</p>"),
        ("See [*Teleport*](#teleport).", '<p>See <span class="ref"><em>Teleport</em></span>.</p>'),
        ('A <glyph font="Spirit Runes">F</glyph> rune', '<p>A <span class="glyph">F</span> rune</p>'),
        ("<!-- include: /books/a/text/b.md -->", '<p class="shared">(Text shared from another passage is printed here, as it is.)</p>'),
        ("<!-- power: /books/a/data/p.yaml -->", '<p class="shared">(A power from another passage is printed here, as it is.)</p>'),
        ("## Cold Rage\nText", "<h3>Cold Rage</h3><p>Text</p>"),
        ('<h2 id="cold-rage-skill">Cold *Rage*</h2>', "<h3>Cold <em>Rage</em></h3>"),
        ("- one\n- two", "<ul><li>one</li><li>two</li></ul>"),
        ("1. one\n2. two", "<ol><li>one</li><li>two</li></ol>"),
        ("A line\n+ 1 NAC", "<p>A line</p><ul><li>1 NAC</li></ul>"),
        ("Year\n1999. Was good", "<p>Year\n1999. Was good</p>"),
        ("<script>alert(1)</script>", "<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>"),
        ("[x](javascript:alert(1))", "<p>[x](javascript:alert(1))</p>"),
    ],
)
def test_preview(text, html):
    assert render(text) == html


def test_preview_is_linear():
    start = time.perf_counter()
    render("*a" * 20000 + "**" * 20000 + "[" * 20000 + "<glyph" * 5000)
    assert time.perf_counter() - start < 2
