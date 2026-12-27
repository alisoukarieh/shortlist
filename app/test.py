"""One check of the whole daily run, with fake `claude` and `spark` programs. No internet, no real data.

python3 app/test.py          run the check
python3 app/test.py --keep   run it, then leave the page open with the fake jobs
"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

root = Path(tempfile.mkdtemp())
os.environ.update(SHORTLIST_ROOT=str(root), SHORTLIST_PORT="8399", FAKE=str(root))
sys.path.insert(0, str(Path(__file__).parent))
sys.dont_write_bytecode = True
import shortlist as s

TODAY = dt.date.today().isoformat()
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
    out = {"jobs": [{"title": t, "company": "", "place": "Paris", "facts": "", "link": c} for t, c in codes + [("Fake", "L99")]]}
elif "links" in data: out = {"offers": 1, "jobs": [{"n": l["n"], "title": l["text"], "company": "", "place": ""} for l in data["links"] if "Cook" in l["text"]]}
elif "jobs" in data:
    out = {"jobs": [{"id": j["id"], "fit": "Night" not in j["title"], "reason": "You do not want night work.", "contract": "Permanent",
        "pay": "€38,000 to €42,000", "hours": "35 a week", "home": "", "why": ["You did this job for 3 years.", "You speak French and English."],
        "check": ["They want someone from 12 January."], "about": "You run the daily life of a 40-person office."} for j in data["jobs"]]}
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


def no_internet(url, read=None):
    if url.endswith("/33/"):
        raise s.Problem("The website blocked the visit.")
    return "Run the office. " * 40


def website(url):
    """Every search page lists one job. The careers page has its jobs on a second page."""
    visited.append(url)
    if "shut.example" in url and not in_safari:
        raise s.Blocked("The website blocked the visit.")
    if "click.example" in url:
        return "<button>Accept</button><div id=app></div>"
    if "more.example" in url:
        return "".join(f'<a href="/{n}">{n}</a>' for n in ("Cook more", "About", "Contact")) + "<button>Load more jobs</button>"
    if "example" in url:
        return '<a href="/list">See all jobs</a>' if url.endswith("/careers") else "".join(
            f'<a href="/{n}">{n} {url}</a>' for n in ("Cook", "About us", "Contact"))
    link = {"meteojob": "/jobs/5", "talent": "/view?id=6", "indeed": "/rc/clk?jk=7&x=1", "hellowork": "/fr-fr/emplois/8.html",
            "francetravail": "/offres/recherche/detail/9"}[s.host(url).split(".")[-2]]
    return f'<nav><a href="{link}">menu</a></nav><a href="/other">Other</a><a href="{link}">Job{len(link)}</a>'


visited, in_safari = [], []


class FakeSafari(s.Safari):
    def read(self, url):
        in_safari.append(url)
        try:
            return website(url)
        finally:
            in_safari.pop()


def run():
    s.start_run()
    while s.load_day(TODAY)["run"]["state"] == "running" or s.RUNNING.locked():
        time.sleep(.05)
    return s.load_day(TODAY)


def fails(work):
    try:
        work()
    except s.Problem:
        return True


s.description, s.time.sleep = no_internet, (lambda real: lambda n: real(min(n, .05)))(time.sleep)
s.BB_FILE, s.fetch, s.Safari, s.check_url, real_check = root / "bb.json", website, FakeSafari, lambda url: None, s.check_url
s.prepare()
s.write_json(s.SETTINGS, {**s.DEFAULT_SETTINGS, "boards_off": [b["name"] for b in s.BOARDS]})
world()
assert fails(s.start_run), "an empty profile must stop the search"
s.PROFILE_FILE.write_text("I am an office manager. No night work. See notes.txt")
(s.PROFILE / "notes.txt").write_text("I speak French.")
(s.PROFILE / "secret.txt").write_text("NOT NAMED")

# Claude fails: nothing is lost, and the same emails are read again later.
(root / "broken").touch()
day = run()
assert not day["jobs"] and not day["alert_mails"] and "Out of credit" in str(day["problems"])
(root / "broken").unlink()

day = run()
jobs = {j["title"]: j for j in day["jobs"]}
assert day["problems"] == [], day["problems"]
assert list(jobs) == ["Office manager", "Night guard", "HR assistant", "Lost link"], "each job once"
assert jobs["Office manager"]["link"] == "https://www.linkedin.com/jobs/view/11/"
assert jobs["Lost link"]["link"] == "", "Claude cannot invent a link"
assert jobs["Night guard"]["removed"] and not jobs["HR assistant"]["removed"]
assert jobs["HR assistant"]["description"] is None and jobs["HR assistant"]["home"] == "Not stated"
sent = (root / "sent.txt").read_text()
assert "SECRET" not in sent and "NOT NAMED" not in sent and "I speak French." in sent
assert "SECRET" not in s.day_path(TODAY).read_text()
assert len(run()["jobs"]) == 4, "a second search adds nothing twice"

# Replies move an application forward only. Unsure ones wait for the person.
office = jobs["Office manager"]["id"]
s.set_job(office, {"choice": "kept"})
world(REPLIES)
day = run()
assert s.find(day, office)["status"] == "Interview" and len(day["check_mails"]) == 1
assert not s.Run.move(office, "Sent", {"date": "2999-01-02"}), "an email never moves a job back"
out = subprocess.run([sys.executable, "-B", s.__file__, "status", office, "Closed"], capture_output=True, text=True)
assert out.stdout == "Office manager: Closed\n", out

# Job websites and careers pages: open ones first, then the ones that need Safari.
for b in s.BOARDS:
    s.change_settings({"board": b["name"], "on": True})
s.change_settings({"board": "Talent.com", "on": False})
s.write_json(s.SETTINGS, {**s.load_settings(), "websites": [
    {"name": n, "url": f"https://{n}.example/careers"} for n in ("open", "shut")]})
day = run()
assert day["problems"] == [], day["problems"]
new = {j["source"]: j["link"] for j in day["jobs"][4:]}
assert new == {"Meteojob": "https://www.meteojob.com/jobs/5", "open": "https://open.example/Cook",
               "Indeed": "https://fr.indeed.com/viewjob?jk=7", "HelloWork": "https://www.hellowork.com/fr-fr/emplois/8.html",
               "France Travail": "https://candidat.francetravail.fr/offres/recherche/detail/9", "shut": "https://shut.example/Cook"}, new
assert day["run"]["search"] == {"words": ["office manager"], "town": "Paris", "area": "75D"}
assert not any("talent.com" in u for u in visited) and any("lieux=75D" in u for u in visited)
assert [day["run"]["steps"][x]["text"] for x in ("sites", "browser")] == ["2 new jobs", "4 new jobs"]
assert len(run()["jobs"]) == 10, "a second search adds nothing twice"

# Company websites that need clicks: Claude in Chrome gets them, and only them, and its file is checked.
links = "".join(f'<a href="/{n}">{n}</a>' for n in ("Cook", "About", "Contact"))
assert not s.site_offers("https://x.example/", lambda u: links + ("" if "p=2" in u else '<p><a href="/?p=2">Load more</a></p>'))[1]
assert s.site_offers("https://x.example/", lambda u: links + '<p><a href="#">Voir plus d\'offres</a></p>')[1]
s.write_json(s.SETTINGS, {**s.load_settings(), "boards_off": [b["name"] for b in s.BOARDS], "websites": [
    {"name": n, "url": f"https://{n}.example/jobs"} for n in ("click", "more")]})
day = run()
assert day["problems"] == [] and [c["name"] for c in day["run"]["clicks"]] == ["click", "more"], day["run"]
assert day["jobs"][-1]["title"] == "Cook more", "the first jobs are kept"
opened = []
s.open_terminal, s.browser = lambda name, command: opened.append(command), lambda: None
assert fails(lambda: s.read_with_claude(TODAY)) and not opened, "no Chrome, no session"
s.browser = lambda: "Google Chrome"
s.CHROME_JOBS.parent.mkdir(exist_ok=True)
s.read_with_claude(TODAY)
assert "--chrome" in opened[0] and "example" not in opened[0]
assert fails(lambda: s.add_from_chrome(TODAY)), "no file yet"
good = {"website": "click", "title": "Baker", "company": "", "place": "Paris", "link": "https://click.example/1", "facts": ""}
s.CHROME_JOBS.write_text(json.dumps({"read": ["click"], "jobs": [
    good, good, {**good, "link": "javascript:alert(1)"}, {**good, "website": "evil", "link": "https://evil.example/"}, "x"]}))
assert s.add_from_chrome(TODAY) == 1 and not s.CHROME_JOBS.exists()
s.start_run(TODAY)
while s.RUNNING.locked():
    time.sleep(.05)
day = s.load_day(TODAY)
assert day["jobs"][-1]["title"] == "Baker" and day["jobs"][-1]["checked"] and day["jobs"][-1]["company"] == "click"
assert [c["name"] for c in day["run"]["clicks"]] == ["more"] and day["run"]["steps"]["sites"]["state"] == "done"
s.check_url = real_check

# bb's key reaches the search, never the applying session.
os.environ.update(ANTHROPIC_BASE_URL="http://127.0.0.1:9/x", BB_ACCOUNT_POOL_PARENT_TOKEN="KEY")
s.use_bb()
assert s.claude_env()["ANTHROPIC_AUTH_TOKEN"] == "KEY" and "ANTHROPIC_BASE_URL" not in s.claude_env(bb=False)
assert s.BB_FILE.stat().st_mode & 0o077 == 0 and not s.claude_ready()["ok"]
s.BB_FILE.unlink()

# Bad input and damaged files.
assert fails(lambda: s.set_job(office, {"title": "x"})) and fails(lambda: s.set_job("../../x-1", {"choice": "kept"}))
for url in ("file:///etc/passwd", "http://127.0.0.1/", "http://192.168.1.1/", "http://[::1]/", "http://169.254.169.254/"):
    assert fails(lambda: s.check_url(url)), url
bad = s.DAYS / "2020-01-01.json"
bad.write_text("{half")
assert fails(lambda: s.set_job("2020-01-01-1", {"choice": "kept"})) and bad.read_text() == "{half"
assert s.state(TODAY)["days"][-1]["note"] == "File damaged"

# Many changes at once: none is lost.
threads = [threading.Thread(target=s.set_job, args=(j["id"], {"opened": True})) for j in day["jobs"] for _ in range(5)]
[t.start() for t in threads], [t.join() for t in threads]
assert all(j["opened"] for j in s.load_day(TODAY)["jobs"])
print("All good")

if "--keep" in sys.argv:
    bad.unlink()
    with s.editing(TODAY) as day:
        for job in day["jobs"]:
            job["opened"] = False
    print("http://127.0.0.1:8399", root)
    s.main([])
