
from flask import Blueprint, request, jsonify, session

from backend.services.crop_service import (
    list_crops,
    get_crop,
    add_crop,
    edit_crop,
    remove_crop
)


crop_bp = Blueprint(
    "crop",
    __name__,
    url_prefix="/api/crops"
)


def admin_required():
    return session.get("admin_id") is not None


@crop_bp.route("/", methods=["GET"])
def get_crops():

    try:
        crops = list_crops()

        return jsonify({
            "success": True,
            "count": len(crops),
            "crops": crops
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to load crops."
        }), 500


@crop_bp.route("/<int:crop_id>", methods=["GET"])
def get_crop_details(crop_id):

    try:
        crop = get_crop(crop_id)

        if not crop:
            return jsonify({
                "success": False,
                "message": "Crop not found."
            }), 404

        return jsonify({
            "success": True,
            "crop": crop
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to load crop details."
        }), 500


@crop_bp.route("/", methods=["POST"])
def create_crop():

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Valid JSON data is required."
        }), 400

    try:
        crop_id = add_crop(
            crop_name=data.get("crop_name"),
            description=data.get("description"),
            season=data.get("season"),
            soil_type=data.get("soil_type"),
            water_requirement=data.get("water_requirement")
        )

        return jsonify({
            "success": True,
            "message": "Crop added successfully.",
            "crop_id": crop_id
        }), 201

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to add crop."
        }), 500


@crop_bp.route("/<int:crop_id>", methods=["PUT"])
def update_crop_details(crop_id):

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Valid JSON data is required."
        }), 400

    try:
        updated = edit_crop(
            crop_id=crop_id,
            crop_name=data.get("crop_name"),
            description=data.get("description"),
            season=data.get("season"),
            soil_type=data.get("soil_type"),
            water_requirement=data.get("water_requirement")
        )

        if not updated:
            return jsonify({
                "success": False,
                "message": "Crop not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Crop updated successfully."
        }), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to update crop."
        }), 500


@crop_bp.route("/<int:crop_id>", methods=["DELETE"])
def delete_crop_details(crop_id):

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    try:
        deleted = remove_crop(crop_id)

        if not deleted:
            return jsonify({
                "success": False,
                "message": "Crop not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Crop deleted successfully."
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to delete crop."
        }), 500
