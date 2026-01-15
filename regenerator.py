import os
import cv2
import numpy as np
from PIL import Image
import subprocess
from datetime import datetime, timedelta

import random
import traceback
import shutil

def log(message):
    print(f"[LOG {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")

# Path to ExifTool executable (allow override via env or PATH discovery)
EXIFTOOL_PATH = (
    os.environ.get("EXIFTOOL_PATH")
    or shutil.which("exiftool")
    or "exiftool"
)


def check_exiftool():
    try:
        cmd = [EXIFTOOL_PATH, "-ver"]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            log(f"ExifTool detected ({EXIFTOOL_PATH}): {result.stdout.strip()}")
            return True
        else:
            log(f"ExifTool error ({EXIFTOOL_PATH}): {result.stderr}")
            return False
    except Exception as e:
        log(f"ExifTool not found or error: {str(e)}")
        log("Ensure ExifTool is installed at the specified path.")
        return False


def strip_metadata(input_path, output_path):
    if not os.path.exists(input_path):
        log(f"Input file not found: {input_path}")
        return False
    try:
        # Delete the temp output file if it already exists to avoid conflict
        if os.path.exists(output_path):
            os.remove(output_path)
            log(f"Deleted existing temp file: {output_path}")

        # Simplified ExifTool command to strip all metadata
        cmd = [EXIFTOOL_PATH, "-all=", "-overwrite_original", input_path]
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            log("ExifTool ERROR while stripping metadata:")
            log(result.stderr)
            return False
        log("Metadata stripped successfully.")
        return True
    except Exception as e:
        log(f"Error stripping metadata: {str(e)}")
        return False


def add_spoofed_metadata(output_path):
    """
    Adds randomized metadata to simulate an Android 14 phone-taken picture.
    Randomizes month and day within the current year for date fields.
    Uses a safer approach to build and execute the ExifTool command.
    """
    try:
        # Get current time and year as base
        current_time = datetime.now()
        current_year = current_time.year
        
        # Randomize month and day within the current year
        month = random.randint(1, 12)
        day = random.randint(1, 28)  # Safe range for all months to avoid invalid dates
        # Randomize time slightly (within +/- 1 hour) for realism
        time_offset = timedelta(minutes=random.randint(-60, 60))
        spoofed_time = datetime(current_year, month, day, current_time.hour, current_time.minute, current_time.second) + time_offset
        spoofed_time_str = spoofed_time.strftime("%Y:%m:%d %H:%M:%S")
        sub_sec = str(random.randint(100, 999))  # Random sub-second value

        # Device and software info
        device_models = ["SM-S928B", "SM-G998B", "SM-A546B"]  # Galaxy S24 Ultra, S21 Ultra, A54 5G
        model = random.choice(device_models)
        software = "Android 14" if random.random() < 0.9 else "Android 13"

        # Camera settings with randomization
        exposure_times = ["1/1000", "1/500", "1/250", "1/125", "1/60", "1/30", "1/15", "1/8", "1/6", "1/5"]
        exposure_time = random.choice(exposure_times)
        iso_values = [100, 200, 400, 800, 1600, 2000, 3200]
        iso = random.choice(iso_values)
        f_numbers = [1.5, 1.7, 1.8, 2.0, 2.2]
        f_number = random.choice(f_numbers)
        focal_lengths = [5.4, 6.4, 7.0, 8.0]  # In mm
        focal_length = random.choice(focal_lengths)
        focal_length_35mm = round(focal_length * random.uniform(3.8, 4.5))

        # Lens and camera description
        lens_models = [
            f"Samsung Galaxy {model.split('-')[1]} back camera {focal_length}mm f/{f_number}",
            f"Samsung Galaxy {model.split('-')[1]} main camera {focal_length}mm f/{f_number}",
            f"Samsung Galaxy {model.split('-')[1]} wide camera {focal_length}mm f/{f_number}"
        ]
        lens_model = random.choice(lens_models)

        # Brightness and exposure compensation
        brightness_value = round(random.uniform(-2.0, 5.0), 2)
        exposure_comp = round(random.uniform(-1.0, 1.0), 1)

        # GPS data (50% chance of including GPS)
        gps_enabled = random.random() < 0.5
        if gps_enabled:
            lat_deg = random.randint(0, 89)
            lat_min = random.randint(0, 59)
            lat_sec = random.randint(0, 59)
            lat_ref = random.choice(["N", "S"])
            lon_deg = random.randint(0, 179)
            lon_min = random.randint(0, 59)
            lon_sec = random.randint(0, 59)
            lon_ref = random.choice(["E", "W"])
            altitude = random.randint(0, 500)
            gps_time = current_time.strftime("%H:%M:%S")
            gps_date = current_time.strftime("%Y:%m:%d")
            gps_error = random.randint(3, 10)
            gps_latitude = f"{lat_deg} deg {lat_min}' {lat_sec}\" {lat_ref}"
            gps_longitude = f"{lon_deg} deg {lon_min}' {lon_sec}\" {lon_ref}"
        else:
            gps_latitude = ""
            gps_longitude = ""
            gps_time = ""
            gps_date = ""
            gps_error = 0
            altitude = 0

        # Flash setting (30% chance fired)
        flash_status = "Fired" if random.random() < 0.3 else "No Flash"

        # Image dimensions (placeholders for now)
        width_options = [4000, 3840, 3264, 3000]
        height_options = [3000, 2880, 2448, 2250]
        exif_width = random.choice(width_options)
        exif_height = random.choice(height_options)

        # Build ExifTool command as a list to avoid quoting issues
        cmd = [
            EXIFTOOL_PATH,
            "-Make=Samsung",
            f"-Model={model}",
            f"-Software={software}",
            f"-DateTimeOriginal={spoofed_time_str}",
            f"-CreateDate={spoofed_time_str}",
            f"-ModifyDate={spoofed_time_str}",
            f"-SubSecTimeOriginal={sub_sec}",
            f"-SubSecTimeDigitized={sub_sec}",
            f"-ExposureTime={exposure_time}",
            f"-FNumber={f_number}",
            f"-ISO={iso}",
            f"-FocalLength={focal_length} mm",
            f"-FocalLengthIn35mmFormat={focal_length_35mm} mm",
            f"-BrightnessValue={brightness_value}",
            f"-ExposureCompensation={exposure_comp}",
            f"-Flash={flash_status}",
            f"-LensModel={lens_model}",
            "-LensMake=Samsung",
            f"-ExifImageWidth={exif_width}",
            f"-ExifImageHeight={exif_height}",
            "-ExposureProgram=Program AE",
            "-MeteringMode=Multi-segment",
            "-WhiteBalance=Auto",
            "-ExposureMode=Auto",
            "-SceneCaptureType=Standard",
            "-SensingMethod=One-chip color area",
            "-overwrite_original"
        ]

        # Add GPS data only if enabled
        if gps_enabled:
            cmd.extend([
                f"-GPSLatitude={gps_latitude}",
                f"-GPSLongitude={gps_longitude}",
                f"-GPSAltitude={altitude} m Above Sea Level",
                f"-GPSTimeStamp={gps_time}",
                f"-GPSDateStamp={gps_date}",
                f"-GPSHPositioningError={gps_error} m"
            ])

        # Append the output path as the target file
        cmd.append(output_path)

        # Execute command directly as a list to avoid manual string joining/quoting issues
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            log(f"Spoofed Android 14 metadata added to {output_path}")
            return True
        else:
            log(f"Error adding spoofed metadata: {result.stderr}")
            return False
    except Exception as e:
        log(f"Error in add_spoofed_metadata: {str(e)}")
        log(traceback.format_exc())
        return False

def apply_transformations(image):
    try:
        h, w = image.shape[:2]
        aspect_ratio = w / h
        
        # Determine crop percentage per side (15-20% total reduction, split across sides)
        crop_percent = random.uniform(0.075, 0.1)  # 7.5-10% per side (15-20% total)
        crop_h = int(h * crop_percent)
        crop_w = int(w * crop_percent)
        
        # Adjust crop width or height to maintain aspect ratio
        if crop_w / crop_h != aspect_ratio:
            crop_w = int(crop_h * aspect_ratio) if (crop_h * aspect_ratio <= w // 2) else int(crop_w)
            if crop_w > w // 2:
                crop_w = int(w * crop_percent)
                crop_h = int(crop_w / aspect_ratio) if (crop_w / aspect_ratio <= h // 2) else int(crop_h)

        # Ensure crop dimensions are within bounds to avoid excessive cropping
        if crop_h > 0 and crop_w > 0 and h > crop_h * 2 and w > crop_w * 2:
            start_h = crop_h
            end_h = h - crop_h
            start_w = crop_w
            end_w = w - crop_w
            image = image[start_h:end_h, start_w:end_w]
            log(f"Uniform crop applied: {int(crop_percent*100*2)}% total reduction with maintained aspect ratio.")
        else:
            log("Image too small for uniform cropping, skipping.")

        # Add adaptive noise with clipping to avoid overflow
        noise = np.random.normal(0, 5, image.shape).astype(np.int16)
        image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        log("Adaptive noise applied.")

        # JPEG recompression
        for _ in range(3):
            _, buffer = cv2.imencode('.jpg', image, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
            if image is None:
                log("Error during JPEG recompression, skipping further passes.")
                break
        log("JPEG recompression applied.")

        image = randomize_lsb(image)
        image = modify_dct_coefficients(image)
        return image
    except Exception as e:
        log(f"Error in transformations: {str(e)}")
        log(traceback.format_exc())
        return image

def randomize_lsb(image):
    try:
        h, w = image.shape[:2]
        for i in range(h):
            for j in range(w):
                for k in range(3):  # For each color channel
                    pixel = image[i, j, k]
                    # Clear last 3 bits with proper mask (0b11111000 = 248)
                    pixel = (pixel & 0b11111000) | random.randint(0, 7)
                    image[i, j, k] = pixel
        log("LSB randomization applied.")
        return image
    except Exception as e:
        log(f"Error in LSB randomization: {str(e)}")
        log(traceback.format_exc())
        return image

def modify_dct_coefficients(image):
    try:
        image_ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
        channels = list(cv2.split(image_ycrcb))  # Convert tuple to list
        y = channels[0].astype(np.float32)
        y_dct = cv2.dct(y)
        y_dct[1:5, 1:5] += np.random.normal(0, 0.5, (4, 4))
        channels[0] = cv2.idct(y_dct).astype(np.uint8)
        image_ycrcb = cv2.merge(channels)
        image = cv2.cvtColor(image_ycrcb, cv2.COLOR_YCrCb2BGR)
        log("DCT coefficients modified.")
        return image
    except Exception as e:
        log(f"Error in DCT modification: {str(e)}")
        log(traceback.format_exc())
        return image

def spoof_device_noise(image):
    try:
        h, w = image.shape[:2]
        prnu = np.random.normal(0, 1, (h, w, 3)).astype(np.float32)
        prnu = (prnu * 2).astype(np.int16)
        image = np.clip(image.astype(np.int16) + prnu, 0, 255).astype(np.uint8)
        log("Device-specific PRNU noise applied.")
        return image
    except Exception as e:
        log(f"Error in PRNU noise application: {str(e)}")
        log(traceback.format_exc())
        return image

def process_image(input_path, output_dir):
    log(f"Processing {input_path}")
    temp_path = os.path.join(output_dir, "temp.jpg")
    output_filename = f"pro_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(100000, 999999)}_e52575dc28c39f@c.jpeg"
    output_path = os.path.join(output_dir, output_filename)

    try:
        # Pre-cleanup: Remove temp file if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)
            log(f"Pre-cleaned existing temp file: {temp_path}")

        # Step 1: Strip metadata
        if not strip_metadata(input_path, temp_path):
            log("Failed to strip metadata, aborting.")
            return

        # Step 2: Load image for transformations directly after stripping
        shutil.copy(input_path, temp_path)  # Copy original to temp after stripping
        image = cv2.imread(temp_path)
        if image is None:
            log(f"Error loading image from {temp_path}. Check file format or corruption.")
            return

        # Step 3: Apply anti-forensic transformations
        image = apply_transformations(image)

        # Step 4: Spoof device noise
        image = spoof_device_noise(image)

        # Step 5: Save processed image
        if cv2.imwrite(output_path, image):
            log(f"Image saved to {output_path}")
        else:
            log("Failed to save processed image.")

        # Step 6: Add spoofed metadata for Android 14 simulation
        if os.path.exists(output_path):
            if not add_spoofed_metadata(output_path):
                log("Failed to add spoofed metadata, continuing.")

    except Exception as e:
        log(f"Unexpected error during processing: {str(e)}")
        log(traceback.format_exc())
    finally:
        # Cleanup
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                log(f"Cleaned up temp file: {temp_path}")
            except Exception as e:
                log(f"Error cleaning up temp file: {str(e)}")

if __name__ == "__main__":
    input_dir = os.path.join(os.getcwd(), "input")
    output_dir = os.path.join(os.getcwd(), "output")

    if not os.path.exists(input_dir):
        os.makedirs(input_dir)
        log(f"Created input directory: {input_dir}")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        log(f"Created output directory: {output_dir}")

    if not check_exiftool():
        log("ExifTool not available, script will exit.")
        exit(1)

    log("Image Regenerator started.")
    files = os.listdir(input_dir)
    if not files:
        log("No files found in input directory.")
    for filename in files:
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            process_image(os.path.join(input_dir, filename), output_dir)
    log("Processing complete.")