code = open("app.py").read()

new_code = '''
# ===== STORY TIMER + RESHARE INFO (ADDED SAFELY) =====
@app.route("/api/stories/list")
def api_stories_list():
    stories = _load_json("stories.json", [])
    now = time.time()
    fresh = [s for s in stories if now - s.get("time", now) < 86400]
    seen = []
    for s in fresh:
        if s.get("name") not in seen:
            seen.append(s.get("name"))
    return {"owners": seen, "stories": fresh}

@app.route("/api/story/info/<owner>")
def api_story_info(owner):
    stories = _load_json("stories.json", [])
    now = time.time()
    fresh = [s for s in stories if now - s.get("time", now) < 86400 and s.get("name") == owner]
    if not fresh:
        return {"found": False}
    s = fresh[0]
    return {"found": True, "name": s.get("name"), "img": s.get("img"), "reshared_from": s.get("reshared_from", ""), "caption": s.get("caption", "")}

@app.after_request
def inject_story_timer(resp):
    try:
        if resp.content_type and "text/html" in resp.content_type:
            html = resp.get_data(as_text=True)
            if "</body>" in html and "story-timer-injected" not in html:
                js = """
<div id="story-timer-injected">
  <div id="progressWrap" style="position:fixed;top:0;left:0;right:0;height:4px;background:rgba(255,255,255,.3);z-index:10000;display:none">
    <div id="progressBar" style="height:100%;width:0%;background:white;transition:none"></div>
  </div>
  <div id="originalBadge" style="position:fixed;top:12px;left:12px;z-index:10000;background:rgba(0,0,0,.6);color:white;padding:6px 10px;border-radius:20px;font-size:13px;font-family:sans-serif;display:none"></div>
</div>
<script>
(function(){
  // Only run on story viewer pages: /story/<name> or /s1 /s2 etc
  let path = window.location.pathname;
  let isStory = path.startsWith('/story/') || /^\\/s\\d+$/.test(path);
  if(!isStory) return;

  document.getElementById('progressWrap').style.display = 'block';

  let owner = path.split('/').pop();
  // For /s1 style pages, try to get owner from page title/text
  if(/^s\\d+$/.test(owner)){
    let t = document.body.innerText.match(/([A-Za-z0-9_ ]+)'s Story/);
    if(t) owner = t[1].trim();
  }

  const DURATION = 10000; // 10 seconds
  let remaining = DURATION;
  let lastTick = Date.now();
  let paused = false;
  let timerId = null;
  let ownersList = [];

  // Show "Reshared from @OriginalUser" if this story was reshared
  fetch('/api/story/info/' + encodeURIComponent(owner))
    .then(r => r.json())
    .then(d => {
      if(d.found && d.reshared_from){
        let b = document.getElementById('originalBadge');
        b.innerText = '🔄 Reshared from @' + d.reshared_from;
        b.style.display = 'block';
      }
    }).catch(()=>{});

  // Get list of story owners for auto-advance
  fetch('/api/stories/list')
    .then(r => r.json())
    .then(d => { ownersList = d.owners || []; })
    .catch(()=>{});

  function goNext(){
    if(ownersList.length > 0){
      let idx = ownersList.indexOf(owner);
      if(idx >= 0 && idx < ownersList.length - 1){
        window.location.href = '/story/' + encodeURIComponent(ownersList[idx+1]);
        return;
      }
    }
    // No next story -> go home
    window.location.href = '/';
  }

  function tick(){
    if(paused) return;
    let now = Date.now();
    remaining -= (now - lastTick);
    lastTick = now;

    let pct = Math.max(0, Math.min(100, ((DURATION - remaining) / DURATION) * 100));
    document.getElementById('progressBar').style.width = pct + '%';

    if(remaining <= 0){
      clearInterval(timerId);
      goNext();
    }
  }

  timerId = setInterval(tick, 50);

  function pauseStory(e){
    // Don't pause when tapping buttons/inputs in the social bar
    if(e.target.closest('#social-bar-injected')) return;
    paused = true;
  }
  function resumeStory(){
    if(!paused) return;
    paused = false;
    lastTick = Date.now(); // resume from last count, no jump
  }

  // Hold to pause - touch + mouse
  document.addEventListener('touchstart', pauseStory, {passive:true});
  document.addEventListener('touchend', resumeStory);
  document.addEventListener('touchcancel', resumeStory);
  document.addEventListener('mousedown', pauseStory);
  document.addEventListener('mouseup', resumeStory);
  document.addEventListener('mouseleave', resumeStory);
})();
</script>
"""
                html = html.replace("</body>", js + "</body>")
                resp.set_data(html)
    except Exception as e:
        print("timer inject error", e)
    return resp
# ===== END STORY TIMER =====
'''

if "STORY TIMER" in code:
    print("Timer already patched, skipping")
else:
    if 'if __name__' in code:
        code = code.replace('if __name__', new_code + '\nif __name__', 1)
    else:
        code += new_code
    open("app.py", "w").write(code)
    print("Story timer added successfully!")
