from PIL import Image
from transformers import AutoTokenizer, AutoProcessor, AutoModelForImageTextToText
from loguru import logger
import time
import os
import json
import re
# os.environ["TORCH_CUDA_ARCH_LIST"] = "12.1"

model_path = "nanonets/Nanonets-OCR2-3B"

model = AutoModelForImageTextToText.from_pretrained(
    model_path, 
    torch_dtype="auto", 
    device_map="auto", 
    attn_implementation="eager"
)
model.eval()

tokenizer = AutoTokenizer.from_pretrained(model_path)
processor = AutoProcessor.from_pretrained(model_path)

def extract_json(text: str):
    """
    Robust JSON extractor for LLM outputs.
    Handles:
    - ```json fences
    - extra text before/after JSON
    - multiline JSON
    """
    if not text or not text.strip():
        raise ValueError("Empty model output")

    # 1. Remove markdown code fences
    text = text.strip()
    text = re.sub(r"^```(?:json)?", "", text, flags=re.IGNORECASE).strip()
    text = re.sub(r"```$", "", text).strip()

    # 2. Try direct JSON parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 3. Fallback: extract first {...} block
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group())

    raise ValueError("No valid JSON found in model output")


def ocr_page_with_nanonets_s(image_path, model, processor, max_new_tokens=4096):
    # prompt = """Extract all the available data from given invoice in structure JSON format including line items.
    # Only output the JSON. No other text before or after."""
    prompt = """You are a highly accurate OCR and information extraction system specialized in alcohol distributor invoices.
Your task:
Extract ALL readable information from the given invoice image and return it as ONE single, VALID JSON object.

STRICT RULES:
- Output ONLY the JSON object.
- Do NOT include explanations, markdown, comments, or extra text.
- Do NOT wrap the JSON in code fences.
- The output MUST be valid JSON and parseable.
- Preserve original text exactly as it appears (no normalization unless specified).
- If a field is missing or not applicable:
  - Use empty string "" for text fields
  - Use null for optional or unknown fields
- Include EVERY line item exactly as shown on the invoice (do not merge or drop rows).

----------------------------------
LINE ITEM SIZE & PACK RULES
----------------------------------
The SIZE column may contain two values:

- First value → size
- Second value → pack

Examples:
- "750ML 24"   → size="750ML", pack="24"
- "187ML 12"   → size="187ML", pack="12"
- "12Z 2/12"   → size="12Z",  pack="2/12"

If only one value exists, put it in "size" and leave "pack" as "".

----------------------------------
OUTPUT JSON SCHEMA (EXACT)
----------------------------------

{
  "distributor_name": "",
  "distributor_address": "",
  "city": "",
  "country": "",
  "distributor_state_permit_no": "",
  "distributor_phone": "",
  "sold_to_name": "",
  "sold_to_address": "",
  "sold_to_phone": "",
  "customer_account_no": "",
  "invoice_no": "",
  "invoice_date": "",
  "page_no": "",
  "customer_purchase_order_no": null,
  "route_no": "",
  "salesman_liquor": "",
  "salesman_wine": "",
  "salesman_beer": "",
  "salesman_misc": "",
  "license_liquor": "",
  "license_wine": "",
  "license_beer": "",
  "special_instructions": null,

  "items": [
    {
      "line_no": "",
      "product_code": "",
      "upc": "",
      "case_quantity": 0,
      "bottle_quantity": 0,
      "size": "",
      "pack": "",
      "description": "",
      "unit_price": 0,
      "discount": 0,
      "net_bottle_price": 0,
      "net_amount": 0
    }
  ],

  "summary_breakdown": [
    {
      "bottles": 0,
      "cases": 0,
      "liters": 0,
      "category_description": "",
      "local_tax": 0,
      "net_amount": 0
    }
  ],

  "total_bottles_footer": "",
  "total_each_footer": "",
  "total_net_amount_due": 0
}

----------------------------------
FINAL INSTRUCTION
----------------------------------
Return ONLY the JSON object above, fully populated with extracted values.
Do NOT include any text before or after the JSON.
"""

    image = Image.open(image_path)
    messages = [
        {"role": "system", "content": "You are a precise data extraction assistant specialized in processing distributor invoices. Always respond with exactly the requested JSON format and nothing else."},
        {"role": "user", "content": [
            {"type": "image", "image": f"file://{image_path}"},
            {"type": "text", "text": prompt},
        ]},
    ]
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = processor(text=[text], images=[image], padding=True, return_tensors="pt")
    inputs = inputs.to(model.device)
    
    output_ids = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
    generated_ids = [output_ids[len(input_ids):] for input_ids, output_ids in zip(inputs.input_ids, output_ids)]
    
    output_text = processor.batch_decode(generated_ids, skip_special_tokens=True, clean_up_tokenization_spaces=True)
    return output_text[0]


if __name__ == "__main__":
    image_path = "test_image/Georgia_new_merged_page-0101.jpg"
    
    start_time = time.time()
    result = ocr_page_with_nanonets_s(
        image_path, 
        model, 
        processor, 
        max_new_tokens=15000
    )
    end_time = time.time()

    # ---- Parse JSON ----
    # extracted_data = extract_json(result)

    # # ---- Save JSON ----
    # output_dir = "output_json"
    # os.makedirs(output_dir, exist_ok=True)

    # output_file = os.path.join(
    #     output_dir,
    #     os.path.basename(image_path).replace(".jpg", ".json")
    # )

    # with open(output_file, "w", encoding="utf-8") as f:
    #     json.dump(extracted_data, f, indent=2, ensure_ascii=False)

    # logger.success(f"JSON saved to: {output_file}")
    logger.success(result)
    logger.info(f"Execution time: {end_time - start_time:.2f} seconds")

