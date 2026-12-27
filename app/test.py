"""One check of the whole search, with fake `claude` and `spark` programs. No internet, no real data.

python3 app/test.py
"""
import contextlib
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

root = Path(tempfile.mkdtemp())
os.environ.update(SHORTLIST_ROOT=str(root), FAKE=str(root))
sys.path.insert(0, str(Path(__file__).parent))
sys.dont_write_bytecode = True
import shortlist as s

TODAY, YESTERDAY, BEFORE = ((dt.date.today() - dt.timedelta(days=n)).isoformat() for n in range(3))
MAIL = {"account": "me", "date": s.now(), "flags": [], "id": 1, "subject": "3 new jobs",
        "from": [{"email": "jobalerts-noreply@linkedin.com", "name": "LinkedIn"}]}
BODY = "\n".join(f"[{t}](https://www.linkedin.com/comm/jobs/view/{n}/?trk=x&otpToken=SECRET)" for n, t in
                 [(11, "Office manager"), (22, "Night guard"), (33, "HR assistant"), (11, "Office manager")])
REPLIES = [{"date": "2999-01-01T00:00:00Z", "id": n, "subject": sub, "body": "Company 11 says hello", "to": [],
            "from": [{"email": "hr@c11.example", "name": "HR"}]} for n, sub in [(8, "Interview"), (9, "Thank you")]]

FAKES = {"spark": '''#!/usr/bin/python3
import json, os, sys
d = json.load(open(os.environ["FAKE"] + "/spark.json"))
a = sys.argv[1:]
if a[0] == "thread": print(json.dumps({"link": "https://spark.example/m", "messages": [{"id": 1, "body": d["body"]}]}))
elif a[0] == "accounts": print('{"accounts": []}')
elif a[1] == "--filter": print(json.dumps({"emails": [d["mail"]] if "jobalerts" in a[2] else []}))
else: print(json.dumps({"matches": d["replies"] if a[1] == "Company 11" else []}))
''', "claude": '''#!/usr/bin/python3
import json, os, re, sys
if sys.argv[1:3] == ["auth", "status"]: print('{"loggedIn": true}'); sys.exit()
text = sys.stdin.read()
with open(os.environ["FAKE"] + "/sent.txt", "a") as f: f.write(text)
if os.path.exists(os.environ["FAKE"] + "/broken"): print('{"is_error": true, "result": "Out of credit"}'); sys.exit(1)
data = json.loads(text.split("DATA:\\n", 1)[1])
if "applications" in data:
    job = data["applications"][0]["id"]
    out = {"emails": [{"email": e["email"], "job": job, "kind": "interview" if "Interview" in e["subject"] else "received",
                       "sure": "Interview" in e["subject"]} for e in data["emails"]]}
elif list(data) == ["profile"]: out = {"words": ["office manager", " "], "town": "Paris", "area": "75"}
elif "results" in data:
    codes = re.findall(r"(\\w+) \\[(L\\d+)\\]", data["results"][0]["page"])
    out = {"jobs": [{"title": t, "company": "", "place": "Paris", "facts": "", "link": c, "posted": "Il y a 3 jours" if "Old" in t else "Aujourd'hui"} for t, c in codes + [("Fake", "L99")]]}
elif "links" in data: out = {"offers": 1, "jobs": [{"n": l["n"], "title": l["text"], "company": "", "place": ""} for l in data["links"] if "Cook" in l["text"]]}
elif "jobs" in data:
    out = {"jobs": [{"id": j["id"], "fit": "Night" not in j["title"], "match": 5 if "HR" in j["title"] else 9, "reason": "You do not want night work.", "contract": "Permanent",
        "pay": "€38,000 to €42,000", "hours": "35 a week", "home": "", "why": ["You did this job for 3 years.", "You speak French and English."],
        "check": ["They want someone from 12 January."], "about": "You run the daily life of a 40-person office.",
        "posted": "5 days ago" if "Stale" in j["title"] else "", "applicants": "45" if "HR" in j["title"] else "none"} for j in data["jobs"]]}
else:
    rows = [("Office manager", "L1", 11), ("Night guard", "L2", 22), ("HR assistant", "L3", 33), ("Office manager", "L4", 11), ("Lost link", "L99", 44)]
    out = {"jobs": [{"email": 0, "title": t, "company": f"Company {n}", "place": "Paris", "link": l, "facts": ""} for t, l, n in rows]}
print(json.dumps({"is_error": False, "result": "", "structured_output": out}))
'''}
(root / "bin").mkdir()
for name, code in FAKES.items():
    (root / "bin" / name).write_text(code)
    (root / "bin" / name).chmod(0o755)
os.environ["PATH"] = f"{root / 'bin'}:{os.environ['PATH']}"


def world(replies=()):
    (root / "spark.json").write_text(json.dumps({"mail": MAIL, "body": BODY, "replies": list(replies)}))


def offer(url, read=None):
    if url in trouble:
        raise trouble[url]
    return "Run the office. " * 40, posted.get(url, "")


def website(url):
    """Every search page lists one job. The careers page has its jobs on a second page."""
    visited.append(url)
    for part, error in trouble.items():
        if part in url:
            raise error
    if "shut.example" in url and not in_safari:
        raise s.Blocked("The website blocked the visit.")
    if "click.example" in url:
        return "<button>Accept</button><div id=app></div>"
    if "more.example" in url:
        return "".join(f'<a href="/{n}">{n}</a>' for n in ("Cook more", "About", "Contact")) + "<button>Load more jobs</button>"
    if "example" in url:
        return '<a href="/list">See all jobs</a>' if url.endswith("/careers") else "".join(
            f'<a href="/{n}">{n} {url}</a>' for n in ("Cook", "About us", "Contact", *added))
    link = {"meteojob": "/jobs/5", "talent": "/view?id=6", "indeed": "/rc/clk?jk=7&x=1", "hellowork": "/fr-fr/emplois/8.html",
            "francetravail": "/offres/recherche/detail/9"}[s.host(url).split(".")[-2]]
    old = f'<a href="{link}1">Old</a>' if added else ""
    return f'<nav><a href="{link}">menu</a></nav><a href="/other">Other</a><a href="{link}">Job{len(link)}</a>{old}'


visited, in_safari, trouble, posted, added = [], [], {}, {}, []


class FakeSafari(s.Safari):
    def read(self, url):
        in_safari.append(url)
        try:
            return website(url)
        finally:
            in_safari.pop()


def cli(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        s.main(list(args))
    return out.getvalue()


def run(*args):
    visited.clear()
    cli("find", *args)
    return s.load_day(TODAY)


def fails(work):
    try:
        work()
    except s.Problem as e:
        return str(e)


real_description, s.description, s.time.sleep = s.description, offer, lambda n: None
s.BB_FILE, s.fetch, s.Safari, s.check_url, real_check = root / "bb.json", website, FakeSafari, lambda url: None, s.check_url
s.online = lambda: True
s.prepare()
OFF = [b["name"] for b in s.BOARDS]


def settings(**changes):
    s.write_json(s.SETTINGS, {**s.load_settings(), **changes})


settings(boards_off=OFF)
world()
assert fails(run), "an empty profile must stop the search"
s.PROFILE_FILE.write_text("I am an office manager. No night work. See notes.txt")
(s.PROFILE / "notes.txt").write_text("I speak French.")
(s.PROFILE / "secret.txt").write_text("NOT NAMED")

# Claude fails: nothing is lost, and the same emails are read again later.
(root / "broken").touch()
day = run()
assert not day["jobs"] and not day["alert_mails"] and "Out of credit" in str(day["problems"])
(root / "broken").unlink()

# The connection drops while the offers are read. The next search reads only the rest, with its description.
HR = "https://www.linkedin.com/jobs/view/33/"
trouble[HR] = s.Offline("The internet connection dropped.")
out = cli("find")
day = s.load_day(TODAY)
assert [j["details"] for j in day["jobs"]] == ["ok", "ok", None, None] and not any(j["checked"] for j in day["jobs"])
assert "4 jobs to check" in out and "connection dropped" in out and "continues with only these" in out, out
del trouble[HR]
sent_before = (root / "sent.txt").read_text().count("may contain job offers")
day = run()
assert (root / "sent.txt").read_text().count("may contain job offers") == sent_before, "finished emails are not read again"
jobs = {j["title"]: j for j in day["jobs"]}
assert day["problems"] == [], day["problems"]
assert {t: j["id"] for t, j in jobs.items()} == {"Office manager": 1, "Night guard": 2, "HR assistant": 3, "Lost link": 4}, "each job once"
assert jobs["Office manager"]["link"] == "https://www.linkedin.com/jobs/view/11/"
assert jobs["Lost link"]["link"] == "", "Claude cannot invent a link"
assert jobs["Night guard"]["removed"] and not jobs["HR assistant"]["removed"] and jobs["Office manager"]["match"] == 5
assert "Run the office" in jobs["HR assistant"]["description"] and jobs["HR assistant"]["home"] == "Not stated"
sent = (root / "sent.txt").read_text()
assert "SECRET" not in sent and "NOT NAMED" not in sent and "I speak French." in sent
assert "SECRET" not in s.day_path(TODAY).read_text()
assert len(run()["jobs"]) == 4, "a second search adds nothing twice"

# The person chooses with numbers. One wrong number changes nothing.
assert fails(lambda: cli("keep", "1", "99")) and s.get_job(1)["choice"] is None
assert fails(lambda: cli("keep", "one")) and fails(lambda: cli("status", "1", "Hired"))
assert cli("keep", "1,", "2") == "kept: 1 Office manager, Company 11\nkept: 2 Night guard, Company 22\n"
assert not s.get_job(2)["removed"], "the person can bring a removed job back"
cli("drop", "2"), cli("drop", "rest")
assert [s.get_job(n)["choice"] for n in (1, 2, 3, 4)] == ["kept", "dropped", "dropped", "dropped"]

# Replies move an application forward only. Unsure ones wait for the person.
world(REPLIES)
day = run()
assert s.get_job(1)["status"] == "Interview" and len(day["check_mails"]) == 1
assert not s.Run.move(1, "Sent", {"date": "2999-01-02"}), "an email never moves a job back"
assert "Thank you" in s.TABLE.read_text() and fails(lambda: cli("checked", "2"))
cli("checked", "1")
assert "Thank you" not in s.TABLE.read_text()
out = subprocess.run([sys.executable, "-B", s.__file__, "status", "1", "closed"], capture_output=True, text=True)
assert out.stdout == "Office manager: Closed\n", out

# Dates, as the websites write them. An unclear or future date is no date.
midnight = dt.datetime.now().replace(hour=0, minute=0, second=1).astimezone()
for text, day in [("Aujourd'hui", TODAY), ("Publié hier", YESTERDAY), ("il y a 2 jours", BEFORE), ("il y a 2 minutes", TODAY), ("1 day ago", YESTERDAY),
                  (BEFORE, BEFORE), (str(int(midnight.timestamp() * 1000)), TODAY), (midnight.isoformat(), TODAY),
                  (midnight.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.123Z"), TODAY),
                  ("3 décembre", ""), ("2999-01-01", ""), ("2026-99-99", ""), (None, ""), ("soon", "")]:
    assert s.day_from(text) == day, (text, s.day_from(text), day)
page = '<script type="application/ld+json">{"@type": "JobPosting", "description": "Work", "datePosted": "%s"}</script><p>Over 200 applicants</p>' % YESTERDAY
text, day = real_description("https://x.example/", lambda u: page)
assert day == YESTERDAY and text.startswith("Over 200 applicants"), (text, day)
assert s.get_job(3)["applicants"] == "45" and s.get_job(1)["applicants"] == ""

# Job websites and careers pages: open ones first, then the ones that need Safari.
settings(boards_off=["Talent.com"], websites=[{"name": n, "url": f"https://{n}.example/careers"} for n in ("open", "shut")])
posted.update({"https://open.example/Cook": TODAY, "https://shut.example/Cook": TODAY})
trouble["hellowork"] = s.TryAgain("The website asks if you are a person.")
day = run()
assert [p["where"] for p in day["problems"]] == ["HelloWork"], day["problems"]
del trouble["hellowork"]
day = run()
assert day["problems"] == [] and {s.host(u) for u in visited} == {"www.hellowork.com"}, "only the failed website is read again"
new = {j["source"]: j["link"] for j in day["jobs"][4:]}
assert new == {"Meteojob": "https://www.meteojob.com/jobs/5", "open": "https://open.example/Cook",
               "Indeed": "https://fr.indeed.com/viewjob?jk=7", "HelloWork": "https://www.hellowork.com/fr-fr/emplois/8.html",
               "France Travail": "https://candidat.francetravail.fr/offres/recherche/detail/9", "shut": "https://shut.example/Cook"}, new
assert day["run"]["search"] == {"words": ["office manager"], "town": "Paris", "area": "75D"}
assert len(run("again")["jobs"]) == 10 and len({s.host(u) for u in visited}) == 6, "looks everywhere, adds nothing twice"
assert not any("talent.com" in u for u in visited) and any("lieux=75D" in u for u in visited)
assert any("facetSince=1&" in u for u in visited) and any("d=h" in u for u in visited), "the first search reads only today"
run("open")
assert {s.host(u) for u in visited} == {"open.example"} and "Meteojob" in fails(lambda: run("nowhere"))

# The connection drops in the middle of the websites: the search stops at once, then continues there.
trouble["indeed"] = s.Offline("The internet connection dropped.")
run("again")
assert not any("francetravail" in u for u in visited)
del trouble["indeed"]
run()
assert {s.host(u) for u in visited} == {"fr.indeed.com", "www.hellowork.com", "candidat.francetravail.fr", "shut.example"}, visited

# A person can fix a Safari problem, so a description gets one more try, not more.
with s.editing(TODAY) as day:
    s.add_jobs(day, [{"title": "Clerk", "company": "Z", "link": "https://www.hellowork.com/fr-fr/emplois/77.html"}])
trouble["https://www.hellowork.com/fr-fr/emplois/77.html"] = s.TryAgain("Safari is not allowed.")
run()
assert s.get_job(11)["details"] is None and not s.get_job(11)["checked"]
run()
assert s.get_job(11)["details"] == "Safari is not allowed." and s.get_job(11)["checked"]

# Websites that need clicks: Claude gets them with a browser, and its file is checked.
links = "".join(f'<a href="/{n}">{n}</a>' for n in ("Cook", "About", "Contact"))
assert not s.site_offers("https://x.example/", lambda u: links + ("" if "p=2" in u else '<p><a href="/?p=2">Load more</a></p>'))[1]
assert s.site_offers("https://x.example/", lambda u: links + '<p><a href="#">Voir plus d\'offres</a></p>')[1]
settings(boards_off=OFF, websites=[{"name": "click", "url": "https://click.example/jobs"},
                                   {"name": "more", "url": "https://more.example/jobs", "company": False}])
day = run()
assert day["problems"] == [] and [c["name"] for c in day["run"]["clicks"]] == ["click", "more"], day["run"]
assert day["jobs"][-1]["title"] == "Cook more" and day["jobs"][-1]["company"] == "", "the first jobs are kept"
assert '"click"' in cli("websites") and fails(lambda: cli("add")), "no file yet"
good = {"website": "click", "title": "Baker", "company": "", "place": "Paris", "link": "https://click.example/1", "facts": ""}
s.CHROME_JOBS.write_text(json.dumps({"read": ["click"], "jobs": [
    good, good, {**good, "link": "javascript:alert(1)"}, {**good, "website": "evil", "link": "https://evil.example/"}, "x",
    {**good, "website": s.BY_HAND, "title": "a|b <img> [x](y)", "link": "https://hand.example/(1)|"}]}))
cli("add")
day = s.load_day(TODAY)
assert [(j["title"], j["company"], j["checked"]) for j in day["jobs"][-2:]] == [("Baker", "click", True), ("a|b <img> [x](y)", "", True)]
assert [c["name"] for c in day["run"]["clicks"]] == ["more"] and not s.CHROME_JOBS.exists()
assert r"[a\|b &lt;img&gt; \[x\](y)](https://hand.example/%281%29%7C)" in s.TABLE.read_text(), "text from offers stays text"
s.check_url = real_check

# Documents: the Mac makes the PDF, and the table links to it.
cli("keep", "13")
assert fails(lambda: cli("pdf", "13"))
folder = root / json.loads(cli("job", "13").split("\n", 1)[1])["folder"]
folder.mkdir(parents=True)
(folder / "CV - Zoé.html").write_text("<h1>Zoé</h1>" + "<p>Line</p>" * 60)
assert cli("pdf", "13").endswith("pages: 2\n") and "Zoé" in s.file_text(folder / "CV - Zoé.pdf") and ".pdf)" in s.TABLE.read_text()

# bb's key reaches the search, never a session in Chrome.
os.environ.update(ANTHROPIC_BASE_URL="http://127.0.0.1:9/x", BB_ACCOUNT_POOL_PARENT_TOKEN="KEY")
s.use_bb()
assert s.claude_env()["ANTHROPIC_AUTH_TOKEN"] == "KEY" and "ANTHROPIC_BASE_URL" not in s.claude_env(bb=False)
assert s.BB_FILE.stat().st_mode & 0o077 == 0 and not s.claude_ready()["ok"]
s.BB_FILE.unlink()

# Bad input and damaged files.
assert fails(lambda: s.set_job(1, {"title": "x"}))
for url in ("file:///etc/passwd", "http://127.0.0.1/", "http://192.168.1.1/", "http://[::1]/", "http://169.254.169.254/"):
    assert fails(lambda: s.check_url(url)), url
right = s.SETTINGS.read_text()
for wrong in ('{"websites": [{"name": "x", "url": "x.example"}]}', '{"websites": [{"name": "Indeed", "url": "https://x.example"}]}',
              '{"boards_off": ["indeed"]}', '{"cv": "yes"}', '{"websites": 3}', "{half"):
    s.SETTINGS.write_text(wrong)
    assert fails(s.load_settings), wrong
s.SETTINGS.write_text(right)
bad = s.DAYS / "2020-01-01.json"
bad.write_text('{"jobs": [\n  {\n   "id": 500,\n half')
assert fails(lambda: s.set_job(500, {"choice": "kept"})) and "half" in bad.read_text() and "is damaged" in cli("show")
with s.editing(TODAY) as day:
    s.add_jobs(day, [{"title": "Last"}])
assert s.get_job(501)["title"] == "Last", "a number is never used twice"

# Many changes at once: none is lost. Two searches at once: the second one stops.
threads = [threading.Thread(target=s.set_job, args=(j["id"], {"choice": "kept"})) for j in s.load_day(TODAY)["jobs"] for _ in range(5)]
[t.start() for t in threads], [t.join() for t in threads]
assert all(j["choice"] == "kept" for j in s.load_day(TODAY)["jobs"])
with s.one_search():
    assert "running now" in fails(run)

# Two days later, one day was skipped: the search covers the last day that worked, the skipped day and today.
s.write_json(s.day_path(BEFORE), {**s.load_day(TODAY), "date": BEFORE})
s.day_path(TODAY).unlink()
settings(boards_off=[n for n in OFF if n != "Meteojob"], websites=[
    {"name": n, "url": f"https://{n}.example/careers"} for n in ("open", "fresh")])
with s.editing(BEFORE) as day:
    day["run"]["done"], day["run"]["clicks"] = ["sites/Meteojob", "sites/open"], []
added += ["Cook two", "Cook old", "Cook Stale"]
posted.update({"https://open.example/Cook old": "2020-01-01", "https://fresh.example/Cook two": TODAY})
out = cli("find")
day = s.load_day(TODAY)
assert s.Run().since("sites/open") == BEFORE and s.Run().since("sites/fresh") == TODAY and BEFORE in out, out
assert any("facetSince=3&" in u for u in visited), visited
shown = {(j["source"], j["title"].split(" http")[0]) for j in day["jobs"] if not j["removed"]}
assert shown == {("open", "Cook two"), ("fresh", "Cook two")}, "no old job, and at a first visit only jobs with a date"
assert "Old" not in str(day["jobs"]) and "| Posted |" in s.TABLE.read_text() and "Cook old" not in s.TABLE.read_text()
assert not any(j["source"] == "open" for j in run("again")["jobs"][len(day["jobs"]):]), "nothing twice"

# Indeed gives its dates in the code of the page. A link that is not in that list is false.
ms = int(dt.datetime.now().timestamp() * 1000) - 1000
codes = "".join(f'"jobkey":"{k}","x":1,"pubDate":{n} ' for k, n in (("a1", ms), ("b2", ms - 9 * 86400000)))
source = f"<script>{codes}</script>" + "".join(f'<a href="/viewjob?jk={k}">{t}</a>' for k, t in (("a1", "Today"), ("b2", "Past"), ("c3", "False")))
r = s.Run()
r.profile = ""
assert r.board(s.BOARDS[2], lambda u: source, TODAY) == 1 and s.load_day(TODAY)["jobs"][-1]["title"] == "Today"

# What Claude still has to ask, and the file that opens the Claude app.
assert "Jobs I want" in s.profile_missing() and "Email" in s.profile_missing()
s.PROFILE_FILE.write_text((s.APP / "profile-template.md").read_text().replace("Email:", "Email: a@b.example"))
assert "Email" not in s.profile_missing() and "Phone" in s.profile_missing()
assert f"folder={s.urllib.parse.quote(str(root), safe='')}".encode() in s.START.read_bytes()

# The form script, in the Mac's own web engine: it fills in what it can, says what it cannot, and never sends.
page = root / "form.html"
page.write_text("""<meta charset="utf-8"><form>
<div><label for="a">First name *</label><input id="a"></div>
<div style="position:absolute;left:-9999px"><label for="trap">Website</label><input id="trap"></div>
<div><label for="b">City</label><select id="b"><option value="">Choose</option><option value="1">Paris</option><option value="2">Lyon</option></select></div>
<div><p>Can you work here?</p><label><input type="radio" name="w" value="1">Yes</label><label><input type="radio" name="w" value="0">No</label></div>
<div><p>Languages</p><label><input type="checkbox" name="l">French</label><label><input type="checkbox" name="l">English</label></div>
<div><label for="c">Level</label><span><span><input id="c" role="combobox" aria-controls="list"></span></span><ul id="list" role="listbox" hidden><li role="option">None</li><li role="option">Good</li></ul></div>
<div><label for="d">Why?</label><textarea id="d" maxlength="5"></textarea></div>
<div><label for="e">CV</label><input id="e" name="cv" type="file"></div>
<div><label for="g">Password</label><input id="g" type="password"></div>
<button>Send</button><button type="button" id="send">Send now</button></form>
<script>
window.setTimeout = done => { const c = new MessageChannel(); c.port1.onmessage = done; c.port2.postMessage(0) }  // A page without a window gets no timers.
""" + (s.APP / "form.js").read_text() + """
let sent = 0
document.forms[0].addEventListener("submit", e => { e.preventDefault(); sent++ })
send.onclick = () => sent++
c.onkeyup = e => list.hidden = e.key === "Escape"
list.onclick = e => { c.value = e.target.innerText }
const result = async task => { shortlistForm(task); while (!shortlistResult) await new Promise(r => setTimeout(r, 20)); return JSON.parse(shortlistResult) }
;(async () => {
  const read = await result(null)
  const filled = await result({1: "Zo\u00e9", 2: "lyon", 3: "Yes", 4: ["English"], 5: "good", 6: "Too long", 7: {name: "CV.pdf", type: "application/pdf", data: "JVBERg=="}, 9: "x"})
  window.out = JSON.stringify({read, filled, sent, size: e.files[0].size, trap: trap.value, checked: [...document.querySelectorAll(":checked")].map(x => x.parentElement.innerText)})
})().catch(e => window.out = "Error " + e)
</script>""", encoding="utf-8")
done = json.loads(subprocess.run(["osascript", "-l", "JavaScript", "-e", """ObjC.import("WebKit")
function run([path]) {
  const view = $.WKWebView.alloc.initWithFrame($.NSMakeRect(0, 0, 900, 900)), url = $.NSURL.fileURLWithPath(path)
  view.loadFileURLAllowingReadAccessToURL(url, url)
  let out = ""
  for (let i = 0; i < 300 && !out; i++) {
    $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(.1))
    view.evaluateJavaScriptCompletionHandler("window.out || ''", (value, error) => { out = value.js || "" })
  }
  return out
}""", str(page)], capture_output=True, text=True).stdout)
assert [(f["type"], f.get("options")) for f in done["read"]["fields"]] == [
    ("text", None), ("list", ["Paris", "Lyon"]), ("choose one", ["Yes", "No"]), ("choose any", ["French", "English"]),
    ("search list", ["None", "Good"]), ("long text", None), ("file", None)], done["read"]
assert [f["question"] for f in done["read"]["fields"]][:4] == ["First name *", "City", "Can you work here?", "Languages"], done["read"]
now = {f["n"]: (f["value"], "problem" in f) for f in done["filled"]["fields"]}
assert now == {1: ("Zoé", False), 2: ("Lyon", False), 3: ("Yes", False), 4: ("English", False), 5: ("Good", False),
               6: ("", True), 7: ("CV.pdf", False)}, now
assert done["filled"]["wrong"] == ["9"] and done["size"] == 4 and not done["trap"] and done["sent"] == 0, done

# An offer that links to its form: the form opens in the same window. Only documents can be attached.
forms = {"https://offer.example": {"fields": [], "links": ["https://form.example"]},
         "https://form.example": {"fields": [{"n": 1, "type": "text"}, {"n": 2, "type": "file"}], "links": []}}
opened, tasks, s.check_url = [], [], lambda url: None
s.Safari.script, s.Safari.read = staticmethod(lambda *a: "7"), lambda self, url: opened.append(url)
s.form_task = lambda window, answers=None: tasks.append(answers) or forms[opened[-1]]
assert "form.example" not in cli("form", "https://offer.example") and opened == list(forms)
assert json.loads(s.FORM.read_text()) == {"window": "7", "files": [2]}
cli("form", "here")
assert opened == list(forms) and "Lever" in (root / "learnings.md").read_text(), "the page that is open, and no other"
s.write_json(s.ANSWERS, {"1": "Ali", "2": "settings.json"})
assert "Field 2" in fails(lambda: cli("fill")) and tasks[-1] is None
(s.DOCUMENTS / "1-x").mkdir(parents=True, exist_ok=True)
(s.DOCUMENTS / "1-x/CV.pdf").write_bytes(b"%PDF")
s.write_json(s.ANSWERS, {"1": "Ali", "2": "documents/1-x/CV.pdf"})
cli("fill")
assert tasks[-1]["1"] == "Ali" and tasks[-1]["2"]["data"] == "JVBERg==" and not s.ANSWERS.exists()
print("All good")
