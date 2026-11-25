from flask import Flask, render_template, request
from detecteur import analyser

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    resultat = None
    message = ""
    if request.method == "POST":
        message = request.form.get("message", "")
        if message.strip():
            resultat = analyser(message)
    return render_template("index.html", resultat=resultat, message=message)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)