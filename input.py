import pdfplumber
import re
import os

# ---- Keyword Map ----
CHARGE_KEYWORDS = {
    'fixed'          : 'Fixed Charges',
    'energy'         : 'Energy Charges',
    'ppac'           : 'Power Purchase Adjustment (PPAC)',
    'surcharge'      : 'Surcharge',
    'electricity tax': 'Electricity Tax',
    'subsidy'        : 'Subsidy',
    'arrear'         : 'Arrears / Previous Due',
    'current demand' : 'Current Demand (Total Bill)',
    'net amount'     : 'Net Amount Payable',
    'amount payable' : 'Amount Payable',
    'lpsc'           : 'Late Payment Surcharge',
    'payment'        : 'Last Payment Received',
}

# ---- FUNCTION 1: Read PDF ----
def read_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text

# ---- FUNCTION 2: Extract Amounts & Dates ----
def extract_fields(text):
    fields = {}
    amounts      = re.findall(r'(?:Rs\.?|₹|`)\s*(\d{1,6}(?:,\d{3})*(?:\.\d{1,2})?)', text)
    plain_amounts = re.findall(r'\b(\d{1,6}(?:,\d{3})*\.\d{2})\b', text)
    all_amounts  = list(set(amounts + plain_amounts))
    dates        = re.findall(r'\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}', text)
    word_dates   = re.findall(r'\d{2}-[A-Z]{3}-\d{4}', text)
    fields['amounts'] = sorted(all_amounts, key=lambda x: float(x.replace(',','')), reverse=True)
    fields['dates']   = dates + word_dates
    return fields

# ---- FUNCTION 3: Identify Charges ----
def identify_charges(text):
    identified  = []
    seen_labels = []
    lines = text.split('\n')
    for line in lines:
        line_lower = line.lower()
        numbers = re.findall(r'\b\d{1,6}(?:,\d{3})*\.\d{2}\b', line)
        if not numbers:
            continue
        for keyword, label in CHARGE_KEYWORDS.items():
            if keyword in line_lower and label not in seen_labels:
                identified.append({'label': label, 'amount': numbers[-1]})
                seen_labels.append(label)
                break

    return identified

# ---- FUNCTION 4: Print Table ----
def show_charges(charges):
    print("\n========= IDENTIFIED CHARGES =========")
    print(f"{'Charge Type':35} {'Amount (₹)':>12}")
    print("-" * 49)
    for item in charges:
        print(f"{item['label']:35} {item['amount']:>12}")
    print("=" * 49)

# ---- MAIN ----
print("=== AI Explain My Bill ===")
file_path = input("Enter full path of your bill PDF: ")

if not os.path.exists(file_path):
    print("File not found! Check the path.")
elif file_path.endswith('.pdf'):
    text    = read_pdf(file_path)
    fields  = extract_fields(text)
    charges = identify_charges(text)
    print("\nAll amounts found:", fields['amounts'])
    print("Dates found      :", fields['dates'])
    show_charges(charges)
else:
    print("Please provide a .pdf file.")