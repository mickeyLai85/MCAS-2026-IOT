import os
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from groq import Groq


# ==========================================
# 環境變數
# ==========================================

load_dotenv(".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b",
)

SECRET_KEY = os.getenv("SECRET_KEY")


if not GROQ_API_KEY:
    raise RuntimeError(
        "找不到 GROQ_API_KEY，"
        "請先在 .env 中設定。"
    )

if not SECRET_KEY or SECRET_KEY == "CHANGE_ME":
    raise RuntimeError(
        "請在 .env 設定 SECRET_KEY。"
    )


# ==========================================
# Flask
# ==========================================

app = Flask(__name__)

app.secret_key = SECRET_KEY


# Lab 用簡化帳號
USERS = {
    "admin": "1234",
}


# ==========================================
# Groq
# ==========================================

groq_client = Groq(
    api_key=GROQ_API_KEY
)


def ask_groq(message, history):

    # 系統提示
    messages = [
        {
            "role": "system",
            "content":
                "你是一個親切的 AI 助理，"
                "請使用繁體中文回答問題。"
        }
    ]

    # 加入之前的聊天紀錄
    messages.extend(history)

    # 加入目前問題
    messages.append({
        "role": "user",
        "content": message,
    })

    print(
        "[Groq] 正在送出問題：",
        message,
    )

    response = (
        groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
        )
    )

    reply = (
        response
        .choices[0]
        .message
        .content
        or ""
    ).strip()

    if not reply:
        reply = "Groq 模型沒有回傳文字內容。"

    print(
        "[Groq] 模型回答完成"
    )

    return reply


# ==========================================
# Login Required
# ==========================================

def login_required(view):

    @wraps(view)
    def wrapped(*args, **kwargs):

        if "user" not in session:

            if request.path.startswith("/api/"):

                return jsonify({
                    "error": "請先登入"
                }), 401

            return redirect(
                url_for("login")
            )

        return view(*args, **kwargs)

    return wrapped


# ==========================================
# Login
# ==========================================

@app.route(
    "/",
    methods=["GET", "POST"],
)
def login():

    if request.method == "POST":

        username = (
            request.form
            .get("username", "")
            .strip()
        )

        password = request.form.get(
            "password",
            "",
        )

        if (
            username in USERS
            and USERS[username] == password
        ):

            session.clear()

            session["user"] = username

            # 建立新的聊天紀錄
            session["groq_history"] = []

            return redirect(
                url_for("chat_room")
            )

        return render_template(
            "login.html",
            msg="帳號或密碼錯誤",
        )

    if "user" in session:

        return redirect(
            url_for("chat_room")
        )

    return render_template(
        "login.html"
    )


# ==========================================
# Chat Page
# ==========================================

@app.get("/chat")
@login_required
def chat_room():

    return render_template(
        "chat.html",
        username=session["user"],
    )


# ==========================================
# Groq API
# ==========================================

@app.post("/api/chat")
@login_required
def api_chat():

    data = (
        request.get_json(
            silent=True
        )
        or {}
    )

    message = str(
        data.get("message", "")
    ).strip()

    if not message:

        return jsonify({
            "error": "訊息不可為空"
        }), 400

    if len(message) > 2000:

        return jsonify({
            "error": "訊息過長"
        }), 400

    try:

        # 取得之前的聊天紀錄
        history = session.get(
            "groq_history",
            [],
        )

        print(
            "[DEBUG] 聊天紀錄數量：",
            len(history),
        )

        # 呼叫 Groq
        reply = ask_groq(
            message,
            history,
        )

        # 儲存使用者問題
        history.append({
            "role": "user",
            "content": message,
        })

        # 儲存模型回答
        history.append({
            "role": "assistant",
            "content": reply,
        })

        # 避免 Session 太大
        # 只保留最近 10 則訊息
        history = history[-10:]

        session["groq_history"] = history

        return jsonify({
            "reply": reply
        })

    except Exception as error:

        print(
            "[Groq API Error]",
            repr(error),
        )

        return jsonify({
            "error":
                "Groq API 呼叫失敗，"
                "請檢查 API Key、"
                "網路或模型設定。"
        }), 502


# ==========================================
# Reset Conversation
# ==========================================

@app.post("/api/reset")
@login_required
def reset_chat():

    session["groq_history"] = []

    print(
        "[Groq] 已開始新的對話"
    )

    return jsonify({
        "ok": True
    })


# ==========================================
# Logout
# ==========================================

@app.post("/logout")
@login_required
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# ==========================================
# Run Server
# ==========================================

if __name__ == "__main__":

    print(
        "=== Lab6-4 Groq Flask Server ==="
    )

    print(
        "Provider：Groq"
    )

    print(
        "Model：",
        GROQ_MODEL,
    )

    print(
        "Listening on "
        "http://0.0.0.0:3000"
    )

    print(
        "帳號：admin"
    )

    print(
        "密碼：1234"
    )

    app.run(
        host="0.0.0.0",
        port=3000,
        debug=False,
    )