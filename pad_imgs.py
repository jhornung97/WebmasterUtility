from PIL import Image, ImageOps
import os
import sys

def pad_to_ratio(image, target_ratio=(2,3), fill_color=None):
    """
    Pads the image to the target aspect ratio with the specified fill color.
    
    :param image: PIL Image object
    :param target_ratio: Tuple representing the target aspect ratio (width, height)
    :param fill_color: Color to use for padding (default is white)
    :return: Padded PIL Image object
    """
    width, height = image.size
    target_h, target_w = target_ratio

    if width / height < target_w / target_h:
        new_width = int(round(height * target_w / target_h))
        new_height = height
    else:
        new_width = width
        new_height = int(round(width * target_h / target_w))

    if fill_color is None:
        if image.mode == "RGBA":
            fill_color = (255, 255, 255, 0)
        elif image.mode == "RGB":
            fill_color = (255, 255, 255)
        elif image.mode == "L":
            fill_color = 255
        else:
            fill_color = (0, 0, 0)

    new_image = Image.new(image.mode, (new_width, new_height), fill_color)
    new_image.paste(image, ((new_width - width) // 2, (new_height - height) // 2))
    
    return new_image

path = sys.argv[1]
base, ext = os.path.splitext(path)

with Image.open(path) as img:
    try:
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass

    padded = pad_to_ratio(img)
    img_format = img.format if img.format else "JPEG"
    save_kwargs = {}
    
    if img_format.upper() ==  "JPEG":
        save_kwargs = {"quality": 95, "optimize": True, "subsampling": 0}
    elif img_format.upper() == "PNG":
        save_kwargs = {"compress_level": 0}
    
    icc_profile = img.info.get("icc_profile")
    if icc_profile:
        save_kwargs["icc_profile"] = icc_profile

    if img_format.upper() == "JPEG" and padded.mode in ("RGBA", "LA", "P"):
        padded = padded.convert("RGB")
    
    padded.save(f"{base}_pad{ext}", img_format, **save_kwargs)
    
    print(f"Saved padded image as {base}_pad{ext}")