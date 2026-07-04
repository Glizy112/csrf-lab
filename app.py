from flask import Flask, request, render_template_string, redirect, make_response
# from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)

# Mock database and session management for simplicity
USER_DATA = {"username": "Alice", "email": "alice@example.com"}
VALID_SESSION_ID = "secret_session_token_123"

# A secret key is required by Flask-WTF to securely sign CSRF tokens
# app.config['SECRET_KEY'] = 'super_secret_crypto_key'

# Global application initialization provides broad protection
# csrf = CSRFProtect(app)

# HTML Template representing a simple user dashboard
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><title>Vulnerable Bank Dashboard</title></head>
<body>
    <h2>Welcome, {{ username }}!</h2>
    <p><strong>Current Email:</strong> {{ email }}</p>
    <hr>
    <h3>Update Email (POST Method)</h3>
    <form action="/update-email-post" method="POST">
    <!-- Use the global function instead of the form object -->
    <!--<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">-->
        <!-- This tag auto-injects a hidden input containing the secure random token value -->
        
        <label>New Email: </label>
        <input type="email" name="email" required>
        <button type="submit">Update POST</button>
    </form>
</body>
</html>
"""

@app.route('/')
def index():
    # Automatically log the user in by setting a session cookie for the demo
    response = make_response(render_template_string(DASHBOARD_TEMPLATE, username=USER_DATA["username"], email=USER_DATA["email"]))
    response.set_cookie('session_id', VALID_SESSION_ID, httponly=False, samesite=None)  #to none and False
    return response

@app.route('/update-email-get', methods=['GET'])
def update_email_get():
    # VULNERABLE: State-changing action via GET request
    cookie = request.cookies.get('session_id')
    if cookie == VALID_SESSION_ID:
        new_email = request.args.get('email')
        if new_email:
            USER_DATA["email"] = new_email
            return f"<h3>GET Success! Email updated to {new_email}</h3><a href='/'>Back</a>"
    return "Unauthorized", 401

@app.route('/update-email-post', methods=['POST'])
def update_email_post():
    # VULNERABLE: State-changing action lacks CSRF tokens
    cookie = request.cookies.get('session_id')
    if cookie == VALID_SESSION_ID:
        new_email = request.form.get('email')
        if new_email:
            USER_DATA["email"] = new_email
            return f"<h3>POST Success! Email updated to {new_email}</h3><a href='/'>Back</a>"
    return "Unauthorized", 401

if __name__ == '__main__':
    app.run(port=5001, debug=True)
