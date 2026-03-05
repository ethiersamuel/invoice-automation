import pdfplumber
from openai import OpenAI
import json
import pandas as pd
import os
import shutil

BASE_PATH = "/Users/samuelethier/Library/CloudStorage/GoogleDrive-ethiersamuel@hotmail.com/My Drive/InvoiceAutomation"
INCOMING_PATH = f"{BASE_PATH}/Incoming"
PROCESSED_PATH = f"{BASE_PATH}/Processed"
OUTPUT_PATH = f"{BASE_PATH}/Output"

def extract_text_from_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def extract_invoice_fields(client, text):
    prompt = f"""
Extract the following fields from this invoice text.
Return JSON only.

Fields:
- vendor
- invoice_number
- invoice_date
- total_amount
- currency

Invoice text:
{text[:4000]}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    return json.loads(response.choices[0].message.content.replace("```json", "").replace("\n", "").replace("```", ""))

def save_to_csv(data):
    os.makedirs(OUTPUT_PATH, exist_ok=True)
    filename = os.path.join(OUTPUT_PATH, "invoices.csv")
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)

def main():
    client = OpenAI()
    results = []
    os.makedirs(PROCESSED_PATH, exist_ok=True)

    for file in os.listdir(INCOMING_PATH):
        if file.endswith(".pdf"):
            path = os.path.join(INCOMING_PATH, file)
            text = extract_text_from_pdf(path)
            fields = extract_invoice_fields(client, text)
            fields["file_name"] = file
            results.append(fields)
            shutil.move(path, os.path.join(PROCESSED_PATH, file))

    save_to_csv(results)
    print(f"Done. Results saved to {OUTPUT_PATH}/invoices.csv")

if __name__ == "__main__":
    main()