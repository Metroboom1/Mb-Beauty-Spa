s = open('app.py').read()
start = s.find('@app.after_request')
end = s.find('app.run', start)
if start != -1 and end != -1:
    s = s[:start] + s[end:]
code = '''
@app.after_request
def add_pwa(resp):
    try:
        if resp.content_type and 'text/html' in resp.content_type:
            html = resp.get_data(as_text=True)
            if 'manifest.json' not in html:
                tags = '<link rel="manifest" href="/manifest.json"><meta name="theme-color" content="#000000"><meta name="mobile-web-app-capable" content="yes"><link rel="apple-touch-icon" href="/static/icon-192.png"><script>if("serviceWorker" in navigator){navigator.serviceWorker.register("/sw.js");}</script>'
                resp.set_data(tags + html)
    except Exception:
        pass
    return resp
'''
s = s.replace("if __name__ == '__main__':", code + "\nif __name__ == '__main__':", 1)
open('app.py','w').write(s)
print('OK')
