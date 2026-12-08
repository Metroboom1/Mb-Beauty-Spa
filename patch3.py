s = open('app.py').read()
code = '''
@app.after_request
def add_pwa(resp):
    try:
        if resp.content_type and 'text/html' in resp.content_type:
            html = resp.get_data(as_text=True)
            if 'manifest.json' not in html:
                tags = '<link rel="manifest" href="/manifest.json"><meta name="theme-color" content="#000000"><meta name="mobile-web-app-capable" content="yes"><link rel="apple-touch-icon" href="/static/icon-192.png"><script>if("serviceWorker" in navigator){navigator.serviceWorker.register("/sw.js");}</script>'
                html = tags + html
                resp.set_data(html)
    except Exception:
        pass
    return resp
'''
if 'add_pwa' not in s:
    if 'app.run' in s:
        s = s.replace('app.run', code + '\napp.run', 1)
    open('app.py','w').write(s)
print('OK')
