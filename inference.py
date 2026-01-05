from ollama import chat
from model.georgia_inv import Invoice
from prompt.georgia_prompts import prompt_for_georgia
import json
from loguru import logger
import ollama
import time
import sys
# IMAGE = r"test_images/Georgia_new_merged_page-0102.jpg"
# JSON_FILE_NAME = "invoice_prompt_1.json"
# MODEL_NAME = "my_finetuned_vision_11b_q4km:latest"
IMAGE = sys.argv[1]
JSON_FILE_NAME = sys.argv[2]
# MODEL_NAME = "georgia-inv:latest"
MODEL_NAME = "georgia-inv-summary:latest"

# MODEL_NAME = "invoice_model_merged_3:latest"

def replace_none_with_empty(obj):
    """
    Recursively replace None values with empty string "".
    Keeps numbers, lists, dicts unchanged.
    """
    if isinstance(obj, dict):
        return {k: replace_none_with_empty(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [replace_none_with_empty(v) for v in obj]
    elif obj is None:
        return ""
    else:
        return obj


start_time_raw = time.time()


response = chat(
  model=MODEL_NAME,
  messages=[{
    'role': 'user',
    'content': prompt_for_georgia,
    'images': [IMAGE],
  }],
  format=Invoice.model_json_schema(),
  options={'temperature': 0},
)

end_time_raw = time.time()

execution_time = round(end_time_raw - start_time_raw, 2)  

logger.success(response.message.content)

try:
    invoice_data = Invoice.model_validate_json(response.message.content)
    invoice_dict = invoice_data.model_dump()
    invoice_dict = replace_none_with_empty(invoice_dict)
    # Save output to JSON file
    with open(JSON_FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(invoice_dict, f, indent=4, ensure_ascii=False)

    print(f"\n✅ Invoice extracted successfully!")
    logger.success(f"⚡ Execution Time: {execution_time} seconds")
    logger.success(f"Time taken for complete in {round(execution_time/60 , 2)} minutes")

except Exception as e:
    print("❌ Error parsing model output:", e)
    print("Raw model output:\n", response.message.content)