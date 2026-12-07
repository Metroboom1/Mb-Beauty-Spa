code = open("app.py").read()

new_code = '''
# ===== LIKE FINAL FIX v4 - SERVER SIDE TOGGLE, BLOCKS OLD COUNTER =====
@app.before_request
def block_old_like_counter():
    # Only intercept old like routes, not our new API routes
    if request.path.startswith("/api/"):
        return None
    # Old routes look like /like/<id>, /like_post/<id>, /post/like/<id>
    if "like" not in request.path.lower():
        return None

    # Get post key = last part of URL, or form/json field
    post_key = request.path.rstrip("/").split("/")[-1]
    if post_key in ("like", "like_post", ""):
        post_key = request.form.get("post_id") or request.form.get("id") or request.args.get("id") or ""
    post_key = str(post_key).strip()
    if not post_key:
        return None

    me = _get_current_user(request.form.to_dict() if request.form else {})
    # If still Guest, use IP + user-agent as stable id so same person can't multi-like
    if me == "Guest":
        me = "user_" + str(abs(hash((request.remote_addr or "") + (request.headers.get("User-Agent") or ""))) % 100000000)

    store = _load_json("post_likes_final.json", {})
    users = list(dict.fromkeys(store.get(post_key, [])))

    # Toggle: owner CAN like, max 1 per user
    if me in users:
        users.remove(me)
    else:
        users.append(me)

    store[post_key] = users
    _save_json("post_likes_final.json", store)
    total = len(users)

    # Sync posts.json so the blue button shows the REAL total
    try:
        posts = _load_json("posts.json", [])
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo", "name")]
                    if post_key in vals or any(post_key in v for v in vals if v) or str(posts.index(p)) == post_key:
                        p["likes"] = total
                        p["liked_by"] = users
            _save_json("posts.json", posts)
        elif isinstance(posts, dict) and post_key in posts:
            posts[post_key]["likes"] = total
            posts[post_key]["liked_by"] = users
            _save_json("posts.json", posts)
    except Exception as e:
        print("like final sync error", e)

    # Go back to previous page instead of running old increment code
    return redirect(request.referrer or "/")
# ===== END LIKE FINAL FIX v4 =====
'''

if "LIKE FINAL FIX v4" in code:
    print("Already patched, skipping")
else:
    if 'if __name__' in code:
        code = code.replace('if __name__', new_code + '\nif __name__', 1)
    else:
        code += new_code
    open("app.py", "w").write(code)
    print("Like final fix v4 added!")
