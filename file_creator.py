from os import makedirs

def create_folder(asset_kind):
    new_folder_path = f"{asset_kind}"
    makedirs(new_folder_path, exist_ok=True)