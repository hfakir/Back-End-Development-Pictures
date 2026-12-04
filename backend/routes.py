from . import app
import os
import json
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "pictures.json")
data: list = json.load(open(json_url))

######################################################################
# RETURN HEALTH OF THE APP
######################################################################


@app.route("/health")
def health():
    return jsonify(dict(status="OK")), 200

######################################################################
# COUNT THE NUMBER OF PICTURES
######################################################################


@app.route("/count")
def count():
    """return length of data"""
    if data:
        return jsonify(length=len(data)), 200

    return {"message": "Internal server error"}, 500


######################################################################
# GET ALL PICTURES
######################################################################
@app.route("/picture", methods=["GET"])
def get_pictures():
    return jsonify(data), 200

######################################################################
# GET A PICTURE
######################################################################


@app.route("/picture/<int:id>", methods=["GET"])
def get_picture_by_id(id):
    for picture in data:
        if picture["id"] == id:
            return jsonify(picture), 200
    return jsonify({"message": "Picture not found"}), 404


######################################################################
# CREATE A PICTURE
######################################################################
@app.route("/picture", methods=["POST"])
def create_picture():
    payload = request.get_json()
    if not payload:
        return jsonify({"Message": "Invalid input"}), 400

    new_id = payload.get("id")
    if new_id is None:
        new_id = max((item["id"] for item in data), default=0) + 1
    elif any(item["id"] == new_id for item in data):
        return jsonify({"Message": f"picture with id {new_id} already present"}), 302

    picture = {
        "id": new_id,
        "pic_url": payload.get("pic_url", ""),
        "event_country": payload.get("event_country", ""),
        "event_state": payload.get("event_state", ""),
        "event_city": payload.get("event_city", ""),
        "event_date": payload.get("event_date", ""),
    }
    data.append(picture)
    return make_response(
        jsonify(picture),
        201,
        {"Location": url_for("get_picture_by_id", id=new_id, _external=True)},
    )

######################################################################
# UPDATE A PICTURE
######################################################################


@app.route("/picture/<int:id>", methods=["PUT"])
def update_picture(id):
    payload = request.get_json()
    for picture in data:
        if picture["id"] == id:
            picture["pic_url"] = payload.get("pic_url", picture["pic_url"])
            picture["event_country"] = payload.get(
                "event_country", picture["event_country"])
            picture["event_state"] = payload.get(
                "event_state", picture["event_state"])
            picture["event_city"] = payload.get(
                "event_city", picture["event_city"])
            picture["event_date"] = payload.get(
                "event_date", picture["event_date"])
            return jsonify(picture), 200
    return jsonify({"message": "picture not found"}), 404

######################################################################
# DELETE A PICTURE
######################################################################


@app.route("/picture/<int:id>", methods=["DELETE"])
def delete_picture(id):
    for index, picture in enumerate(data):
        if picture["id"] == id:
            data.pop(index)
            return "", 204
    return jsonify({"message": "picture not found"}), 404
