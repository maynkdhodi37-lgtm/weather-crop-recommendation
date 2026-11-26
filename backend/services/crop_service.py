
from backend.models.crop_model import (
    get_all_crops,
    get_crop_by_id,
    get_crop_by_name,
    create_crop,
    update_crop,
    delete_crop
)


def list_crops():
    return get_all_crops()


def get_crop(crop_id):
    return get_crop_by_id(crop_id)


def add_crop(
    crop_name,
    description=None,
    season=None,
    soil_type=None,
    water_requirement=None
):
    if not crop_name or not crop_name.strip():
        raise ValueError("Crop name is required.")

    crop_name = crop_name.strip()

    if get_crop_by_name(crop_name):
        raise ValueError("Crop already exists.")

    return create_crop(
        crop_name,
        description,
        season,
        soil_type,
        water_requirement
    )


def edit_crop(
    crop_id,
    crop_name,
    description=None,
    season=None,
    soil_type=None,
    water_requirement=None
):
    if not crop_name or not crop_name.strip():
        raise ValueError("Crop name is required.")

    crop_name = crop_name.strip()

    existing_crop = get_crop_by_name(crop_name)

    if existing_crop and existing_crop["id"] != crop_id:
        raise ValueError("Another crop with this name already exists.")

    return update_crop(
        crop_id,
        crop_name,
        description,
        season,
        soil_type,
        water_requirement
    )


def remove_crop(crop_id):
    return delete_crop(crop_id)
