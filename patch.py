s = open('app.py').read()
s = s.replace('</head>', '''<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#000000">
<meta name="mobile-web-app-capable" content="yes">
<link rel="apple-touch-icon" href="/static/icon-192.png">
<script>if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js');}</script>
</head>''')
s = s.replace("if __name__ == '__main__':", '''@app.route('/manifest.json')
def manifest():
    return app.send_static_file('manifest.json')
@app.route('/sw.js')
def sw():
    return app.send_static_file('sw.js')
if __name__ == '__main__':''')
open('app.py','w').write(s)
print('OK')
