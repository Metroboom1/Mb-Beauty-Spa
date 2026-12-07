code = open("app.py").read()

new_code = '''
# ===== LIKE TOGGLE v2 - ONE LIKE PER USER (ADDED SAFELY) =====
def _get_current_user(req_data=None):
    # Try every common session key your app might use
    for k in ["user", "username", "name", "current_user", "logged_in_user"]:
        if session.get(k):
            return str(session.get(k))
    if req_data and req_data.get("me"):
        return str(req_data.get("me"))
    # Fallback header from frontend localStorage
    if request.headers.get("X-App-User"):
        return request.headers.get("X-App-User")
    return "Guest"

@app.route("/api/v2/story/like", methods=["POST"])
def api_v2_story_like():
    data_req = request.get_json(silent=True) or {}
    owner = data_req.get("owner", "")
    me = _get_current_user(data_req)
    if not owner:
        return {"ok": False, "likes": 0, "liked": False}
    data = _load_json("story_likes.json", {})
    users = data.get(owner, [])
    # Remove duplicates just in case old data has them
    users = list(dict.fromkeys(users))
    if me in users:
        users.remove(me)
        liked = False
    else:
        users.append(me)
        liked = True
    data[owner] = users
    _save_json("story_likes.json", data)
    return {"ok": True, "likes": len(users), "liked": liked, "users": users}

@app.route("/api/v2/story/like/status/<owner>")
def api_v2_story_like_status(owner):
    me = _get_current_user()
    # also allow ?me=username from frontend
    if request.args.get("me"):
        me = request.args.get("me")
    data = _load_json("story_likes.json", {})
    users = list(dict.fromkeys(data.get(owner, [])))
    return {"likes": len(users), "liked": me in users, "users": users}

@app.route("/api/v2/post/like", methods=["POST"])
def api_v2_post_like():
    data_req = request.get_json(silent=True) or {}
    img = data_req.get("img", "")
    me = _get_current_user(data_req)
    if not img:
        return {"ok": False, "likes": 0, "liked": False}
    data = _load_json("post_likes.json", {})
    users = list(dict.fromkeys(data.get(img, [])))
    if me in users:
        users.remove(me)
        liked = False
    else:
        users.append(me)
        liked = True
    data[img] = users
    _save_json("post_likes.json", data)
    return {"ok": True, "likes": len(users), "liked": liked, "users": users}

@app.route("/api/v2/post/like/status")
def api_v2_post_like_status():
    img = request.args.get("img", "")
    me = request.args.get("me") or _get_current_user()
    data = _load_json("post_likes.json", {})
    users = list(dict.fromkeys(data.get(img, [])))
    return {"likes": len(users), "liked": me in users, "users": users}

@app.after_request
def inject_like_toggle_ui(resp):
    try:
        if resp.content_type and "text/html" in resp.content_type:
            html = resp.get_data(as_text=True)
            if "</body>" in html and "like-toggle-v2" not in html:
                js = """
<div id="like-toggle-v2"></div>
<script>
(function(){
  // Get a stable user id for this device/browser if not logged in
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

  // --- STORY LIKE (override old likeStory) ---
  window.likeStory = async function(){
    let btn = document.querySelector('#social-bar-injected button');
    if(btn) btn.disabled = true;
    let owner = window.location.pathname.split('/').pop();
    if(/^s\\d+$/.test(owner)){
      let t = document.body.innerText.match(/([A-Za-z0-9_ ]+)'s Story/);
      if(t) owner = t[1].trim();
    }
    try{
      let r = await fetch('/api/v2/story/like', {
        method:'POST',
        headers:{'Content-Type':'application/json','X-App-User':ME},
        body: JSON.stringify({owner: owner, me: ME})
      });
      let d = await r.json();
      let countEl = document.getElementById('likeCount');
      if(countEl) countEl.innerText = d.likes; // real number from server
      if(btn) btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
    }catch(e){}
    if(btn) setTimeout(()=>btn.disabled=false, 300);
  };

  // On story page load, show correct heart + real count
  let path = window.location.pathname;
  if(path.startsWith('/story/') || /^\\/s\\d+$/.test(path)){
    let owner = path.split('/').pop();
    if(/^s\\d+$/.test(owner)){
      let t = document.body.innerText.match(/([A-Za-z0-9_ ]+)'s Story/);
      if(t) owner = t[1].trim();
    }
    fetch('/api/v2/story/like/status/' + encodeURIComponent(owner) + '?me=' + encodeURIComponent(ME))
      .then(r=>r.json()).then(d=>{
        let countEl = document.getElementById('likeCount');
        if(countEl) countEl.innerText = d.likes;
        let btn = document.querySelector('#social-bar-injected button');
        if(btn) btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
      }).catch(()=>{});
  }

  // --- POST LIKES on home feed ---
  // Add a like button under each post image if not already there
  document.querySelectorAll('img').forEach(function(img){
    let src = img.getAttribute('src') || '';
    // Skip story circles / profile pics (small images)
    if(img.width && img.width < 100) return;
    if(src.includes('profile_')) return;
    if(img.dataset.likeAdded) return;
    img.dataset.likeAdded = '1';

    let bar = document.createElement('div');
    bar.style.cssText = 'display:flex;gap:8px;align-items:center;padding:6px 4px;font-family:sans-serif';
    bar.innerHTML = `<button style="font-size:20px;border:none;background:none;cursor:pointer">🤍 <span>0</span></button>`;
    img.insertAdjacentElement('afterend', bar);
    let btn = bar.querySelector('button');
    let span = bar.querySelector('span');

    // load real count
    fetch('/api/v2/post/like/status?img=' + encodeURIComponent(src) + '&me=' + encodeURIComponent(ME))
      .then(r=>r.json()).then(d=>{
        span.innerText = d.likes;
        btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
      }).catch(()=>{});

    btn.onclick = async function(){
      btn.disabled = true;
      let r = await fetch('/api/v2/post/like', {
        method:'POST',
        headers:{'Content-Type':'application/json','X-App-User':ME},
        body: JSON.stringify({img: src, me: ME})
      });
      let d = await r.json();
      span.innerText = d.likes;
      btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
      setTimeout(()=>btn.disabled=false, 300);
    };
  });
})();
</script>
"""
                html = html.replace("</body>", js + "</body>")
                resp.set_data(html)
    except Exception as e:
        print("like toggle inject error", e)
    return resp
# ===== END LIKE TOGGLE v2 =====
'''

if "LIKE TOGGLE v2" in code:
    print("Already patched, skipping")
else:
    if 'if __name__' in code:
        code = code.replace('if __name__', new_code + '\nif __name__', 1)
    else:
        code += new_code
    open("app.py", "w").write(code)
    print("Like toggle v2 added successfully!")
