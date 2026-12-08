s = open("app.py").read()

old = '''def load(f):
    try: return json.load(open(f))
    except: return []
def save(f, d): json.dump(d, open(f, "w"))'''
assert s.count(old) == 1, f"helpers found: {s.count(old)}"

new = '''_DBURL = os.environ.get("DATABASE_URL", "")
def _db():
    import psycopg2
    return psycopg2.connect(_DBURL)
def load(f):
    if _DBURL:
        try:
            c = _db(); cur = c.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v JSONB)")
            cur.execute("SELECT v FROM kv WHERE k=%s", (f,))
            r = cur.fetchone(); c.commit(); c.close()
            if r is not None: return r[0]
            d = json.load(open(f))
            save(f, d)
            return d
        except Exception:
            pass
    try: return json.load(open(f))
    except: return []
def save(f, d):
    if _DBURL:
        try:
            c = _db(); cur = c.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v JSONB)")
            cur.execute("INSERT INTO kv(k,v) VALUES(%s,%s) ON CONFLICT(k) DO UPDATE SET v=EXCLUDED.v", (f, json.dumps(d)))
            c.commit(); c.close()
            return
        except Exception:
            pass
    json.dump(d, open(f, "w"))'''
s = s.replace(old, new, 1)

old2 = '_data = json.load(open("users.json"))'
assert s.count(old2) == 1, f"page() lookup found: {s.count(old2)}"
s = s.replace(old2, '_data = load("users.json")', 1)

open("app.py", "w").write(s)
print("Patched OK")
