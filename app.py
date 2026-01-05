from flask import Flask, request, jsonify, send_from_directory
import random
import mysql.connector

app = Flask(__name__)

# 🔗 MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="pranay@2203",        # put your MySQL password
    database="online_voting"
)
cursor = db.cursor(dictionary=True)

@app.route("/")
def home():
    return "Online Voting System Running (MySQL)"

@app.route("/ui")
def ui():
    return send_from_directory(".", "index.html")

# 📩 REGISTER
@app.route("/register", methods=["POST"])
def register():
    email = request.json.get("email")

    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    if cursor.fetchone():
        return jsonify({"message": "User already registered"})

    otp = str(random.randint(1000, 9999))

    cursor.execute(
        "INSERT INTO users (email, otp) VALUES (%s, %s)",
        (email, otp)
    )
    db.commit()

    print("OTP (for demo):", otp)
    return jsonify({"message": "OTP sent successfully"})

# 🔐 VERIFY OTP
@app.route("/verify", methods=["POST"])
def verify():
    email = request.json.get("email")
    otp = request.json.get("otp")

    cursor.execute(
        "SELECT * FROM users WHERE email=%s AND otp=%s",
        (email, otp)
    )
    user = cursor.fetchone()

    if not user:
        return jsonify({"message": "Invalid OTP"})

    cursor.execute(
        "UPDATE users SET verified=TRUE WHERE email=%s",
        (email,)
    )
    db.commit()

    return jsonify({"message": "OTP verified successfully"})

# 🗳 VOTE
@app.route("/vote", methods=["POST"])
def vote():
    email = request.json.get("email")
    candidate = request.json.get("candidate")

    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()

    if not user:
        return jsonify({"message": "User not registered"})

    if not user["verified"]:
        return jsonify({"message": "Verify OTP first"})

    if user["voted"]:
        return jsonify({"message": "You have already voted"})

    cursor.execute(
        "UPDATE votes SET vote_count = vote_count + 1 WHERE candidate_name=%s",
        (candidate,)
    )

    cursor.execute(
        "UPDATE users SET voted=TRUE WHERE email=%s",
        (email,)
    )

    db.commit()

    return jsonify({
        "message": "Your voting is successful",
        "reset": True
    })

if __name__ == "__main__":
    app.run(debug=True)
