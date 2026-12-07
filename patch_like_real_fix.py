code = open("app.py").read()

# 1) Disable my earlier v3/v4 interceptors so they don't double-count
code = code.replace(
    "def inject_post_like_fix(resp):\n    try:",
    "def inject_post_like_fix(resp):\n    return resp\n    try:"
)
code = code.replace(
    "def block_old_like_counter():\n    # Only intercept old like routes, not our new API routes",
    "def block_old_like_counter():\n    return None\n    # Only intercept old like routes, not our new API routes"
)

# 2) Add toggle helper before the first route (only once)
helper = '''
def toggle_post_like(posts, i):
    # Username from cookie - same as line 190 uses. Owner CAN like, max 1 per user.
    me = request.cookies.get("username", "") or request.cookies.get("user", "") or ""
    if not me:
        me = "guest_" + str(abs(hash((request.remote_addr or "") + (request.headers.get("User-Agent") or ""))) % 100000000)
    liked_by = posts[i].get("liked_by")
    if not isinstance(liked_by, list):
        liked_by = []
    liked_by = list(dict.fromkeys(liked_by))
    if me in liked_by:
        liked_by.remove(me)
    else:
        liked_by.append(me)
    posts[i]["liked_by"] = liked_by
    posts[i]["likes"] = len(liked_by)

'''
if "def toggle_post_like" not in code:
    code = code.replace("@app.route", helper + "@app.route", 1)

# 3) Replace ONLY the two original +1 lines (lines 54 and 153)
old = 'posts[i]["likes"] = posts[i].get("likes",0)+1'
count = code.count(old)
code = code.replace(old, 'toggle_post_like(posts, i)')
print(f"Replaced {count} original like lines")

open("app.py", "w").write(code)
print("Real like fix applied!")
