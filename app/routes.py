import os
from flask import json, jsonify
from app import app
from app import db
from app.models import Menu
from sqlalchemy.exc import SQLAlchemyError
from flask import json, jsonify, request

APP_VERSION = '1.0.0'

@app.route('/')
def home():
	return jsonify({ "status": "ok" })

@app.route('/menu')
def menu():
    today = Menu.query.first()
    if today:
        body = { "today_special": today.name }
        status = 200
    else:
        body = { "error": "Sorry, the service is not available today." }
        status = 404
    return jsonify(body), status


@app.route('/health')
def health():
    body = {"status": "healthy", "database": "up", "version": APP_VERSION,
            "commit": os.environ.get('RENDER_GIT_COMMIT', 'unknown')}
    try:
        db.session.execute('SELECT 1')
    except SQLAlchemyError:
        body.update(status="unhealthy", database="down")
        return jsonify(body), 503
    return jsonify(body), 200


@app.route('/unsafe-demo')
def unsafe_demo():
    # DELIBERATELY UNSAFE: tests the security gate. Never merge.
    return str(eval(request.args.get('value', '1')))