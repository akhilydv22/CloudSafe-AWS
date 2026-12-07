import os
from flask import Flask, jsonify
import boto3
app = Flask(__name__)
BUCKET_NAME = os.environ["CLOUDSAFE_BUCKET"]
s3 = boto3.client("s3", region_name=os.environ.get("AWS_REGION", "ap-southeast-2"))
@app.route("/")
def home():
    return jsonify(project="CloudSafe", status="Running", server="Amazon EC2", storage="Amazon S3")
@app.route("/files")
def files():
    pages = s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET_NAME)
    return jsonify([{"name": o["Key"], "size": o["Size"]} for p in pages for o in p.get("Contents", [])])

from flask import render_template
@app.route("/dashboard")
def dashboard():
    return render_template("index.html")
from flask import request
from werkzeug.utils import secure_filename
from uuid import uuid4
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
@app.post("/upload")
def upload():
    f = request.files.get("file")
    if not f or not secure_filename(f.filename):
        return jsonify(error="Select a valid file"), 400
    key = uuid4().hex + "-" + secure_filename(f.filename)
    s3.put_object(Bucket=BUCKET_NAME, Key=key, Body=f.read())
    return jsonify(message="Upload successful", filename=key), 201
from flask import send_file
from io import BytesIO
@app.get("/download/<path:key>")
def download(key):
    obj = s3.get_object(Bucket=BUCKET_NAME, Key=key)
    body = obj["Body"]
    try:
        if obj["ContentLength"] > 5 * 1024 * 1024:
            return jsonify(error="File too large"), 413
        data = body.read()
    finally:
        body.close()
    return send_file(BytesIO(data), as_attachment=True, download_name=key.split("/")[-1], mimetype="application/octet-stream")
@app.delete("/delete/<path:key>")
def delete_file(key):
    s3.delete_object(Bucket=BUCKET_NAME, Key=key)
    return jsonify(message="File deleted successfully")
import json, secrets
from pathlib import Path
from datetime import timedelta
from flask import session, redirect, url_for
from werkzeug.security import check_password_hash
AUTH = json.loads(Path.home().joinpath(".cloudsafe-auth.json").read_text())
app.secret_key = AUTH["secret"]
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SECURE=True, SESSION_COOKIE_SAMESITE="Lax", PERMANENT_SESSION_LIFETIME=timedelta(minutes=30))
@app.route("/login", methods=["GET", "POST"])
def login():
    token = session.setdefault("csrf", secrets.token_hex(32))
    error = ""
    if request.method == "POST":
        if request.form.get("csrf") != token:
            return "Invalid request", 403
        if request.form.get("username") == "admin" and check_password_hash(AUTH["password"], request.form.get("password", "")):
            session.clear()
            session["logged_in"] = True
            session["csrf"] = secrets.token_hex(32)
            session.permanent = True
            return redirect("/dashboard")
        error = "Invalid username or password"
    return render_template("login.html", token=token, error=error)
@app.before_request
def protect_routes():
    if request.endpoint == "login" or request.path == "/static/style.css":
        return None
    if not session.get("logged_in"):
        if request.path in ("/", "/dashboard"):
            return redirect("/login")
        return jsonify(error="Login required"), 401
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        token = request.headers.get("X-CSRF-Token") or request.form.get("csrf")
        if not token or token != session.get("csrf"):
            return jsonify(error="Invalid CSRF token"), 403
@app.post("/logout")
def logout():
    session.clear()
    return redirect("/login")
