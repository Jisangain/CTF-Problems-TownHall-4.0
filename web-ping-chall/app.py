from flask import Flask, request, render_template_string
import subprocess

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Hostel Network Diagnostics</title>
</head>
<body>
    <h2>Hostel Network Diagnostic Tool</h2>
    <p>Enter an IP address to check connectivity:</p>
    <form method="POST">
        <input type="text" name="ip" placeholder="127.0.0.1">
        <input type="submit" value="Ping">
    </form>
    <hr>
    <h4>Output:</h4>
    <pre>{{ output }}</pre>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    output = ""
    if request.method == 'POST':
        ip = request.form.get('ip', '')
        
        cmd = f"ping -c 1 {ip}"
        
        try:
            output = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, text=True)
        except subprocess.CalledProcessError as e:
            output = e.output
            
    return render_template_string(HTML_TEMPLATE, output=output)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
