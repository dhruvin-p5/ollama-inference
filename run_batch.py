# import os
# import subprocess
# from loguru import logger

# IMAGE_DIR = "Image_converted"
# OUT_DIR = "invoice_outputs_json"
# MODEL_NAME = "llama3.2-vision"   # <-- change if your model name is different

# os.makedirs(OUT_DIR, exist_ok=True)

# images = sorted(os.listdir(IMAGE_DIR))

# for img in images:
#     img_path = os.path.join(IMAGE_DIR, img)

#     # FIX: Create .json filename correctly for all extensions
#     json_filename = os.path.splitext(img)[0] + ".json"
#     out_path = os.path.join(OUT_DIR, json_filename)

#     # --- RUN THE MAIN SCRIPT ---
#     cmd = f"python3 llama_one.py \"{img_path}\" \"{out_path}\""
#     subprocess.run(cmd, shell=True)

#     # --- UNLOAD MODEL TO CLEAR GPU RAM ---
#     unload_cmd = f"ollama stop {MODEL_NAME}"
#     subprocess.run(unload_cmd, shell=True)

#     logger.success(f"Done → {img} (model unloaded)")	 
import os
import subprocess
from loguru import logger
import re
import time

IMAGE_DIR = "test_image"
OUT_DIR = "georgia_summary_json"
MODEL_NAME = "georgia-inv-summary:latest"   # <-- change if your model name is different

os.makedirs(OUT_DIR, exist_ok=True)

images = sorted(os.listdir(IMAGE_DIR))
# images = sorted([
#     f for f in os.listdir(IMAGE_DIR)
#     if re.search(r"page_(\d+)\.", f) and 80 <= int(re.search(r"page_(\d+)\.", f).group(1)) <= 89
# ])

# Variables to hold batch statistics
total_tokens_processed = 0
total_tokens_extracted = 0
total_time_taken = 0
processed_files = 0
failed_files = 0

batch_start_time = time.time()

for img in images:
    if not any(img.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png']):
        logger.info(f"Skipping non-image file: {img}")
        continue

    img_path = os.path.join(IMAGE_DIR, img)
    json_filename = os.path.splitext(img)[0] + ".json"
    out_path = os.path.join(OUT_DIR, json_filename)

    print(f"--- Processing {img} ---")

    # --- RUN THE MAIN SCRIPT ---
    cmd = f"python3 inference.py \"{img_path}\" \"{out_path}\""
    
    # Run the subprocess and capture its output streams
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    # --- DISPLAY ALL OUTPUT FROM THE SUBPROCESS ---
    # Print the standard output (from 'print' statements)
    if result.stdout:
        print(result.stdout.strip())

    # Print the standard error (where 'loguru' sends its messages)
    if result.stderr:
        print(result.stderr.strip())

    # Combine both outputs for parsing
    output = result.stdout + result.stderr
    try:
        # Parse the statistics from the output
        total_tokens_in_image = int(re.search(r"Total tokens in image: (\d+)", output).group(1))
        tokens_extracted = int(re.search(r"Tokens extracted per image: (\d+)", output).group(1))
        time_taken = float(re.search(r"Time to extract tokens: ([\d.]+)", output).group(1))

        total_tokens_processed += total_tokens_in_image
        total_tokens_extracted += tokens_extracted
        total_time_taken += time_taken
        
        if "Invoice extracted successfully!" in output:
            processed_files += 1
        else:
            failed_files +=1

    except (AttributeError, ValueError):
        logger.error(f"Could not parse token/time stats for {img}. The script output may have changed or an error occurred early.")
        failed_files += 1


    # --- UNLOAD MODEL TO CLEAR GPU RAM ---
    unload_cmd = f"ollama stop {MODEL_NAME}"
    subprocess.run(unload_cmd, shell=True, capture_output=True)

    logger.success(f"Done → {img} (model unloaded)\n")	

batch_end_time = time.time()
total_batch_time = round(batch_end_time - batch_start_time, 2)

# --- Print Final Batch Summary ---
print("\n--- Batch Processing Summary ---")
print(f"Successfully processed files: {processed_files}")
print(f"Failed files: {failed_files}")
print(f"Total tokens in all images: {total_tokens_processed}")
print(f"Total tokens extracted from all images: {total_tokens_extracted}")
print(f"Total time for batch processing: {total_batch_time} seconds")

if processed_files > 0:
    # Use the sum of individual file times for a more accurate average
    average_time = total_time_taken / (processed_files + failed_files) if (processed_files + failed_files) > 0 else 0
    print(f"Average extraction time per image: {round(average_time, 2)} seconds")
print("---------------------------------")