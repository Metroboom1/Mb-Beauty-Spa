code = open("app.py").read()

new_code = '''
# ===== POST LIKE FIX v3 - OWNER CAN LIKE, MAX 1 PER USER =====
@app.route("/api/v3/post/like_toggle", methods=["POST"])
def api_v3_post_like_toggle():
    data_req = request.get_json(silent=True) or {}
    post_key = str(data_req.get("post_key", "")).strip()
    me = _get_current_user(data_req)
    if not post_key:
        return {"ok": False, "likes": 0, "liked": False}

    store = _load_json("post_likes_v3.json", {})
    if post_key not in store:
        # Seed from old likes count in posts.json so the number doesn't reset to 0
        legacy = 0
        posts = _load_json("posts.json", [])
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo")]
                    if post_key in vals or any(post_key in v for v in vals if v):
                        try:
                            legacy = int(p.get("likes", 0))
                        except:
                            legacy = 0
                        break
        elif isinstance(posts, dict):
            p = posts.get(post_key, {})
            if isinstance(p, dict):
                try:
                    legacy = int(p.get("likes", 0))
                except:
                    legacy = 0
        store[post_key] = {"base": legacy, "users": []}

    entry = store[post_key]
    users = list(dict.fromkeys(entry.get("users", [])))  # dedupe, max 1 per user
    base = int(entry.get("base", 0))

    # NOTE: No owner check here - post owner CAN like their own post
    if me in users:
        users.remove(me)
        liked = False
    else:
        users.append(me)
        liked = True

    entry["users"] = users
    entry["base"] = base
    store[post_key] = entry
    _save_json("post_likes_v3.json", store)

    total = base + len(users)

    # Keep posts.json in sync so old pages show the real total
    try:
        posts = _load_json("posts.json", [])
        changed = False
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo")]
                    if post_key in vals or any(post_key in v for v in vals if v):
                        p["likes"] = total
                        p["liked_by"] = users
                        changed = True
        if changed:
            _save_json("posts.json", posts)
    except Exception as e:
        print("sync posts likes error", e)

    return {"ok": True, "likes": total, "liked": liked, "users": users}

@app.route("/api/v3/post/like_status")
def api_v3_post_like_status():
    post_key = request.args.get("post_key", "")
    me = request.args.get("me") or _get_current_user()
    store = _load_json("post_likes_v3.json", {})
    if post_key not in store:
        # Show legacy count before first toggle
        legacy = 0
        posts = _load_json("posts.json", [])
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo")]
                    if post_key in vals or any(post_key in v for v in vals if v):
                        try:
                            legacy = int(p.get("likes", 0))
                        except:
                            legacy = 0
                        break
        return {"likes": legacy, "liked": False, "users": []}
    entry = store[post_key]
    users = list(dict.fromkeys(entry.get("users", [])))
    total = int(entry.get("base", 0)) + len(users)
    return {"likes": total, "liked": me in users, "users": users}

@app.after_request
def inject_post_like_fix(resp):
    try:
        if resp.content_type and "text/html" in resp.content_type:
            html = resp.get_data(as_text=True)
            if "</body>" in html and "post-like-fix-v3" not in html:
                js = """
<div id="post-like-fix-v3"></div>
<script>
(function(){
  function getMe(){
    let me = localStorage.getItem('app_username');
    if(!me){
      me = localStorage.getItem('guest_id');
      if(!me){
        me = 'guest_' + Math.random().toString(36).slice(2,9);
        localStorage.setItem('guest_id', me);
      }
    }
    return me;
  }
  const ME = getMe();

  function findPostKey(el){
    // 1) from href like /like/123 or /like/filename.jpg
    let href = el.getAttribute('href') || '';
    let m = href.match(/like\\/(.+)$/);
    if(m) return decodeURIComponent(m[1]);
    // 2) from onclick
    let oc = el.getAttribute('onclick') || '';
    m = oc.match(/like[^'"]*['"]([^'"]+)['"]/);
    if(m) return m[1];
    // 3) from parent form action
    let form = el.closest('form');
    if(form){
      let act = form.getAttribute('action') || '';
      m = act.match(/like\\/(.+)$/);
      if(m) return decodeURIComponent(m[1]);
      let hidden = form.querySelector('input[type=hidden]');
      if(hidden && hidden.value) return hidden.value;
    }
    // 4) from nearest post image above the button
    let container = el.closest('div');
    for(let i=0;i<6 && container;i++){
      let img = container.querySelector('img');
      if(img && img.getAttribute('src')) return img.getAttribute('src');
      container = container.parentElement;
    }
    // 5) fallback: previous image in document
    let imgs = Array.from(document.querySelectorAll('img'));
    let before = imgs.filter(im => im.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING);
    if(before.length) return before[before.length-1].getAttribute('src');
    return window.location.pathname;
  }

  // Find the old blue "Like (4)" buttons/links
  document.querySelectorAll('a, button, input[type=submit]').forEach(function(el){
    let txt = (el.innerText || el.value || '').trim();
    if(!/^Like\\s*\\(\\d+\\)/i.test(txt)) return;
    if(el.dataset.v3Fixed) return;
    el.dataset.v3Fixed = '1';

    let postKey = findPostKey(el);

    // Load real status
    fetch('/api/v3/post/like_status?post_key=' + encodeURIComponent(postKey) + '&me=' + encodeURIComponent(ME))
      .then(r=>r.json()).then(d=>{
        el.innerText = (d.liked ? '❤️ Liked (' : 'Like (') + d.likes + ')';
      }).catch(()=>{});

    el.addEventListener('click', async function(e){
      e.preventDefault();
      e.stopPropagation();
      el.style.pointerEvents = 'none';
      try{
        let r = await fetch('/api/v3/post/like_toggle', {
          method:'POST',
          headers:{'Content-Type':'application/json','X-App-User':ME},
          body: JSON.stringify({post_key: postKey, me: ME})
        });
        let d = await r.json();
        el.innerText = (d.liked ? '❤️ Liked (' : 'Like (') + d.likes + ')';
      }catch(err){}
      setTimeout(()=>{ el.style.pointerEvents='auto'; }, 300);
    }, true);
  });
})();
</script>
"""
                html = html.replace("</body>", js + "</body>")
                resp.set_data(html)
    except Exception as e:
        print("post like fix inject error", e)
    return resp
# ===== END POST LIKE FIX v3 =====
'''

if "POST LIKE FIX v3" in code:
    print("Already patched, skipping")
else:
    if 'if __name__' in code:
        code = code.replace('if __name__', new_code + '\nif __name__', 1)
    else:
        code += new_code
    open("app.py", "w").write(code)
    print("Post like fix v3 added successfully!")
