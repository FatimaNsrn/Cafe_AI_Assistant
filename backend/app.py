from flask import Flask
from routes.chat import chat_bp

app = Flask(__name__)
app.register_blueprint(chat_bp)


@app.route("/health")
def health():
    return "ok"


if __name__ == "__main__":
    app.run(debug=True)
