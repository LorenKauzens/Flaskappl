from flask import Flask, request, session
from datetime import datetime
import random

app = Flask(__name__)
app.secret_key = 'secret!'  # Needed for session handling

user_db = {"admin": "lorensk", "testuser": "123456"}
failed_logins = {}

@app.route('/', methods=['GET', 'POST'])
def login():
    # Generate CAPTCHA question
    if 'captcha_question' not in session:
        a = random.randint(1, 5)
        b = random.randint(1, 5)
        session['captcha_question'] = f"{a} + {b}"
        session['captcha_answer'] = str(a + b)

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        captcha = request.form.get('captcha')
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        if failed_logins.get(username, 0) >= 5:
            return "🚫 Account locked."

        if captcha != session.get('captcha_answer'):
            return "❌ CAPTCHA failed!"

        if username in user_db and user_db[username] == password:
            session.pop('captcha_question', None)
            session.pop('captcha_answer', None)
            return f"✅ Welcome {username}!"
        else:
            with open('login_attempts.log', 'a') as log:
                log.write(f"[{timestamp}] Failed login for {username}: {password}\n")
            failed_logins[username] = failed_logins.get(username, 0) + 1
            return "❌ Invalid credentials!"

    return f'''
        <form method="post">
            Username: <input name="username"><br>
            Password: <input name="password" type="password"><br>
            CAPTCHA: {session["captcha_question"]} = 
            <input name="captcha"><br>
            <input type="submit" value="Login">
        </form>
    '''

if __name__ == '__main__':
    app.run(port=34224)
