import os
import sys
import datetime
import re
from PIL import Image
from PIL.ExifTags import TAGS

def get_image_creation_date(file_path):
    """Ziska datum porizeni fotografie z EXIF metadat."""
    try:
        image = Image.open(file_path)
        exif_data = image._getexif()
        if exif_data:
            for tag, value in exif_data.items():
                tag_name = TAGS.get(tag, tag)
                if tag_name == 'DateTimeOriginal':
                    return datetime.datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
    except Exception:
        pass # Ignorujeme chyby u jednotlivých souborů
    return None

def find_oldest_date_in_dir(dir_path):
    """Najde nejstarsi datum v souborech v danem adresari."""
    oldest = None
    for file_name in os.listdir(dir_path):
        file_path = os.path.join(dir_path, file_name)
        if file_name.lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff')):
            creation_date = get_image_creation_date(file_path)
            if creation_date:
                if oldest is None or creation_date < oldest:
                    oldest = creation_date
    return oldest

def rename_folders_by_oldest_photo(main_directory):
    """Prejmenuje podslozky na zaklade nejstarsi fotky (i v podslozkach)."""
    if not os.path.exists(main_directory):
        print(f"Chyba: Adresar '{main_directory}' neexistuje.")
        return

    date_pattern = re.compile(r'^\d{6}_')

    for dir_name in os.listdir(main_directory):
        dir_path = os.path.join(main_directory, dir_name)
        
        if os.path.isdir(dir_path):
            # Přeskočit, pokud už začíná datem
            if date_pattern.match(dir_name):
                print(f"Preskakuji: '{dir_name}' (jiz ma datum)")
                continue

            # 1. Zkusíme najít datum přímo v této složce
            oldest_date = find_oldest_date_in_dir(dir_path)

            # 2. Pokud jsme nic nenašli, prohledáme podsložky (o úroveň níže)
            if not oldest_date:
                for sub_name in os.listdir(dir_path):
                    sub_path = os.path.join(dir_path, sub_name)
                    if os.path.isdir(sub_path):
                        sub_date = find_oldest_date_in_dir(sub_path)
                        if sub_date:
                            if oldest_date is None or sub_date < oldest_date:
                                oldest_date = sub_date

            # Pokud jsme datum našli (buď přímo nebo v podsložce), přejmenujeme
            if oldest_date:
                date_prefix = oldest_date.strftime('%y%m%d')
                capitalized_name = dir_name[0].upper() + dir_name[1:]
                new_dir_name = f"{date_prefix}_{capitalized_name}"
                new_dir_path = os.path.join(main_directory, new_dir_name)
                
                if dir_name != new_dir_name:
                    if os.path.exists(new_dir_path):
                        print(f"Varovani: '{new_dir_name}' jiz existuje, vynechavam.")
                    else:
                        print(f"Prejmenovavam: '{dir_name}' -> '{new_dir_name}'")
                        os.rename(dir_path, new_dir_path)
            else:
                print(f"Info: V '{dir_name}' ani v podslozkach nebyly nalezeny fotky s EXIF datem.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        rename_folders_by_oldest_photo(sys.argv[1])
    else:
        print("\nChyba: Nebyla zadana cesta!")