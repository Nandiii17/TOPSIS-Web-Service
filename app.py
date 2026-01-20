from flask import Flask, render_template, request
import pandas as pd
import numpy as np
import os
import smtplib
from email.message import EmailMessage
import re

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def topsis(df, weights, impacts):
    data = df.iloc[:, 1:].astype(float)

    norm = np.sqrt((data ** 2).sum())
    normalized = data / norm

    weighted = normalized * weights

    ideal_best = []
    ideal_worst = []

    for i in range(len(impacts)):
        if impacts[i] == '+':
            ideal_best.append(weighted.iloc[:, i].max())
            ideal_worst.append(weighted.iloc[:, i].min())
        else:
            ideal_best.append(weighted.iloc[:, i].min())
            ideal_worst.append(weighted.iloc[:, i].max())

    dist_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    dist_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    score = dist_worst / (dist_best + dist_worst)
    df["Topsis Score"] = score
    df["Rank"] = score.rank(ascending=False)

    return df

def send_email(receiver, file_path):
    msg = EmailMessage()
    msg["Subject"] = "TOPSIS Result"
    msg["From"] = "nkumari_be23@thapar.edu"
    msg["To"] = receiver
    msg.set_content("Please find the attached TOPSIS result file.")

    with open(file_path, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="octet-stream",
            filename="result.csv"
        )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login("nkumari_be23@thapar.edu", "mrdjzroceelkkbgq")
        smtp.send_message(msg)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["file"]
        weights = request.form["weights"]
        impacts = request.form["impacts"]
        email = request.form["email"]

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return "Invalid email format"

        weights = list(map(float, weights.split(",")))
        impacts = impacts.split(",")

        if len(weights) != len(impacts):
            return "Weights and impacts count mismatch"

        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        df = pd.read_csv(file_path)
        result = topsis(df, weights, impacts)

        result_file = os.path.join(UPLOAD_FOLDER, "result.csv")
        result.to_csv(result_file, index=False)

        send_email(email, result_file)

        return "Result sent successfully via email!"

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)