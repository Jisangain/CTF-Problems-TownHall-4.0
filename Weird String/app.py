from flask import Flask, request, render_template_string
import os

app = Flask(__name__)

TARGET_HASH = "9edf6713ae21b1a80951c3e9aa069a0213a7a4eb"
TARGET_WORD = "townhall"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>String Challenge</title>
    <style>
        body { font-family: monospace; max-width: 600px; margin: 60px auto; padding: 0 20px; background: #111; color: #eee; }
        h2 { color: #0f0; }
        .hash-box { background: #222; border: 1px solid #0f0; padding: 12px 16px; border-radius: 4px; word-break: break-all; font-size: 1.1em; margin: 16px 0; }
        input[type=text] { background: #222; color: #eee; border: 1px solid #555; padding: 8px; width: 260px; font-family: monospace; }
        input[type=submit] { background: #0f0; color: #000; border: none; padding: 8px 16px; cursor: pointer; font-weight: bold; margin-left: 8px; }
        .flag { color: #0f0; font-size: 1.2em; margin-top: 16px; }
        .error { color: #f44; margin-top: 16px; }
        .hint { color: #888; font-size: 0.85em; margin-top: 8px; }
    </style>
</head>
<body>
    <h2>String Challenge</h2>
    <p>We found this string in a leaked credential dump:</p>
    <div class="hash-box">{{ hash }}</div>
    <p>Figure out what word it corresponds to and enter it below to claim your flag.</p>
    <form method="POST">
        <input type="text" name="word" placeholder="enter word" autocomplete="off">
        <input type="submit" value="Submit">
    </form>
{% if flag %}
    <p class="flag">Correct! Here is your flag: <strong>{{ flag }}</strong></p>
    {% elif error %}
    <p class="error">{{ error }}</p>
    {% endif %}
</body>
</html>
"""

FLAG = os.environ.get("FLAG", "FLAG{H4SH_CR4K3R}")

@app.route("/", methods=["GET", "POST"])
def index():
    flag = None
    error = None
    if request.method == "POST":
        word = request.form.get("word", "").strip().lower()
        if word == TARGET_WORD:
            flag = FLAG
        else:
            error = "Wrong word. Keep looking."
    return render_template_string(HTML_TEMPLATE, hash=TARGET_HASH, flag=flag, error=error)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)

