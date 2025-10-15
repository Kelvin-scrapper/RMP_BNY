import pdfplumber
import re
import csv
from collections import OrderedDict

# --- 1. MASTER HEADER LISTS (THE SINGLE SOURCE OF TRUTH FOR OUTPUT ORDER) 

# HEADER ROW 1: Systematic codes.
ALL_HEADERS_ORDERED = [
    "RMP.BNY.CHAR.FUND.YIELD.M", "RMP.BNY.CHAR.FUND.SPREADGOV.M", "RMP.BNY.CHAR.FUND.SPREADLIBOR.M",
    "RMP.BNY.CHAR.FUND.DURATION.M", "RMP.BNY.CHAR.FUND.SPREADDUR.M", "RMP.BNY.CHAR.FUND.MATURITY.M",
    "RMP.BNY.CHAR.FUND.AVCOUPON.M", "RMP.BNY.CHAR.FUND.HOLDINGS.M", "RMP.BNY.CHAR.FUND.ISSUER.M",
    "RMP.BNY.CHAR.FUND.TICKER.M", "RMP.BNY.CHAR.FUND.YTM.M", "RMP.BNY.CHAR.FUND.YTW.M",
    "RMP.BNY.CHAR.FUND.WAL.M", "RMP.BNY.CHAR.FUND.CURYIELD.M", "RMP.BNY.CHAR.BENCH.YIELD.M",
    "RMP.BNY.CHAR.BENCH.SPREADGOV.M", "RMP.BNY.CHAR.BENCH.SPREADLIBOR.M", "RMP.BNY.CHAR.BENCH.DURATION.M",
    "RMP.BNY.CHAR.BENCH.SPREADDUR.M", "RMP.BNY.CHAR.BENCH.MATURITY.M", "RMP.BNY.CHAR.BENCH.AVCOUPON.M",
    "RMP.BNY.CHAR.BENCH.HOLDINGS.M", "RMP.BNY.CHAR.BENCH.ISSUER.M", "RMP.BNY.CHAR.BENCH.TICKER.M",
    "RMP.BNY.CHAR.BENCH.YTM.M", "RMP.BNY.CHAR.BENCH.YTW.M", "RMP.BNY.CHAR.BENCH.WAL.M",
    "RMP.BNY.CHAR.BENCH.CURYIELD.M", "RMP.BNY.DURATION.FUND.MYS.M", "RMP.BNY.DURATION.FUND.THA.M",
    "RMP.BNY.DURATION.FUND.IND.M", "RMP.BNY.DURATION.FUND.IDN.M", "RMP.BNY.DURATION.FUND.COL.M",
    "RMP.BNY.DURATION.FUND.ZAF.M", "RMP.BNY.DURATION.FUND.MEX.M", "RMP.BNY.DURATION.FUND.CHN.M",
    "RMP.BNY.DURATION.FUND.OTHER.M", "RMP.BNY.DURATION.FUND.BRA.M", "RMP.BNY.DURATION.BENCH.MYS.M",
    "RMP.BNY.DURATION.BENCH.THA.M", "RMP.BNY.DURATION.BENCH.IND.M", "RMP.BNY.DURATION.BENCH.IDN.M",
    "RMP.BNY.DURATION.BENCH.COL.M", "RMP.BNY.DURATION.BENCH.ZAF.M", "RMP.BNY.DURATION.BENCH.MEX.M",
    "RMP.BNY.DURATION.BENCH.CHN.M", "RMP.BNY.DURATION.BENCH.OTHER.M", "RMP.BNY.DURATION.BENCH.BRA.M",
    "RMP.BNY.CURRENCY.FUND.MXN.M", "RMP.BNY.CURRENCY.FUND.MYR.M", "RMP.BNY.CURRENCY.FUND.IDR.M",
    "RMP.BNY.CURRENCY.FUND.THB.M", "RMP.BNY.CURRENCY.FUND.ZAR.M", "RMP.BNY.CURRENCY.FUND.INR.M",
    "RMP.BNY.CURRENCY.FUND.BRL.M", "RMP.BNY.CURRENCY.FUND.CZK.M", "RMP.BNY.CURRENCY.FUND.PLN.M",
    "RMP.BNY.CURRENCY.FUND.CNH.M", "RMP.BNY.CURRENCY.FUND.COP.M", "RMP.BNY.CURRENCY.FUND.CNY.M",
    "RMP.BNY.CURRENCY.FUND.RON.M", "RMP.BNY.CURRENCY.FUND.OTHER.M", "RMP.BNY.CURRENCY.BENCH.MXN.M",
    "RMP.BNY.CURRENCY.BENCH.MYR.M", "RMP.BNY.CURRENCY.BENCH.IDR.M", "RMP.BNY.CURRENCY.BENCH.THB.M",
    "RMP.BNY.CURRENCY.BENCH.ZAR.M", "RMP.BNY.CURRENCY.BENCH.INR.M", "RMP.BNY.CURRENCY.BENCH.BRL.M",
    "RMP.BNY.CURRENCY.BENCH.CZK.M", "RMP.BNY.CURRENCY.BENCH.PLN.M", "RMP.BNY.CURRENCY.BENCH.CNH.M",
    "RMP.BNY.CURRENCY.BENCH.COP.M", "RMP.BNY.CURRENCY.BENCH.CNY.M", "RMP.BNY.CURRENCY.BENCH.RON.M",
    "RMP.BNY.CURRENCY.BENCH.OTHER.M"
]

HUMAN_READABLE_HEADERS_ORDERED = [
    "Portfolio Characteristics: Fund: Yield", "Portfolio Characteristics: Fund: Spread to Government",
    "Portfolio Characteristics: Fund: Spread to Libor", "Portfolio Characteristics: Fund: Duration",
    "Portfolio Characteristics: Fund: Spread duration", "Portfolio Characteristics: Fund: Maturity",
    "Portfolio Characteristics: Fund: Average Coupon", "Portfolio Characteristics: Fund: Holdings",
    "Portfolio Characteristics: Fund: Issuer", "Portfolio Characteristics: Fund: Ticker",
    "Portfolio Characteristics: Fund: YTM", "Portfolio Characteristics: Fund: YTW",
    "Portfolio Characteristics: Fund: WAL", "Portfolio Characteristics: Fund: Current yield",
    "Portfolio Characteristics: Benchmark: Yield", "Portfolio Characteristics: Benchmark: Spread to Government",
    "Portfolio Characteristics: Benchmark: Spread to Libor", "Portfolio Characteristics: Benchmark: Duration",
    "Portfolio Characteristics: Benchmark: Spread duration", "Portfolio Characteristics: Benchmark: Maturity",
    "Portfolio Characteristics: Benchmark: Average Coupon", "Portfolio Characteristics: Benchmark: Holdings",
    "Portfolio Characteristics: Benchmark: Issuer", "Portfolio Characteristics: Benchmark: Ticker",
    "Portfolio Characteristics: Benchmark: YTM", "Portfolio Characteristics: Benchmark: YTW",
    "Portfolio Characteristics: Benchmark: WAL", "Portfolio Characteristics: Benchmark: Current yield",
    "Contribution to Duration: Fund: Malaysia", "Contribution to Duration: Fund: Thailand",
    "Contribution to Duration: Fund: India", "Contribution to Duration: Fund: Indonesia",
    "Contribution to Duration: Fund: Colombia", "Contribution to Duration: Fund: South Africa",
    "Contribution to Duration: Fund: Mexico", "Contribution to Duration: Fund: China",
    "Contribution to Duration: Fund: Others", "Contribution to Duration: Fund: Brazil",
    "Contribution to Duration: Benchmark: Malaysia", "Contribution to Duration: Benchmark: Thailand",
    "Contribution to Duration: Benchmark: India", "Contribution to Duration: Benchmark: Indonesia",
    "Contribution to Duration: Benchmark: Colombia", "Contribution to Duration: Benchmark: South Africa",
    "Contribution to Duration: Benchmark: Mexico", "Contribution to Duration: Benchmark: China",
    "Contribution to Duration: Benchmark: Others", "Contribution to Duration: Benchmark: Brazil",
    "Currency Breakdown: Fund: MXN", "Currency Breakdown: Fund: MYR", "Currency Breakdown: Fund: IDR",
    "Currency Breakdown: Fund: THB", "Currency Breakdown: Fund: ZAR", "Currency Breakdown: Fund: INR",
    "Currency Breakdown: Fund: BRL", "Currency Breakdown: Fund: CZK", "Currency Breakdown: Fund: PLN",
    "Currency Breakdown: Fund: CNH", "Currency Breakdown: Fund: COP", "Currency Breakdown: Fund: CNY",
    "Currency Breakdown: Fund: RON", "Currency Breakdown: Fund: Others", "Currency Breakdown: Benchmark: MXN",
    "Currency Breakdown: Benchmark: MYR", "Currency Breakdown: Benchmark: IDR", "Currency Breakdown: Benchmark: THB",
    "Currency Breakdown: Benchmark: ZAR", "Currency Breakdown: Benchmark: INR", "Currency Breakdown: Benchmark: BRL",
    "Currency Breakdown: Benchmark: CZK", "Currency Breakdown: Benchmark: PLN", "Currency Breakdown: Benchmark: CNH",
    "Currency Breakdown: Benchmark: COP", "Currency Breakdown: Benchmark: CNY", "Currency Breakdown: Benchmark: RON",
    "Currency Breakdown: Benchmark: Others"
]


# --- 2. THE ROBUST RELATIONSHIP MAP ---
# This nested dictionary understands the structure of the PDF.
# An item like "Others" can exist in multiple sections without conflict.
RELATIONSHIP_MAP = {
    "PORTFOLIO CHARACTERISTICS": {
        "Yield (%)": ("RMP.BNY.CHAR.FUND.YIELD.M", "RMP.BNY.CHAR.BENCH.YIELD.M"),
        "Spread to Government (bp)": ("RMP.BNY.CHAR.FUND.SPREADGOV.M", "RMP.BNY.CHAR.BENCH.SPREADGOV.M"),
        "Spread to Libor (bp)": ("RMP.BNY.CHAR.FUND.SPREADLIBOR.M", "RMP.BNY.CHAR.BENCH.SPREADLIBOR.M"),
        "Duration (years)": ("RMP.BNY.CHAR.FUND.DURATION.M", "RMP.BNY.CHAR.BENCH.DURATION.M"),
        "Spread duration (years)": ("RMP.BNY.CHAR.FUND.SPREADDUR.M", "RMP.BNY.CHAR.BENCH.SPREADDUR.M"),
        "Maturity (years)": ("RMP.BNY.CHAR.FUND.MATURITY.M", "RMP.BNY.CHAR.BENCH.MATURITY.M"),
        "Average Coupon (%)": ("RMP.BNY.CHAR.FUND.AVCOUPON.M", "RMP.BNY.CHAR.BENCH.AVCOUPON.M"),
        "Average rating (optimistic)": ("RMP.BNY.CHAR.FUND.AVGRATINGOPT.M", "RMP.BNY.CHAR.BENCH.AVGRATINGOPT.M"),
        "Average rating (pessimistic)": ("RMP.BNY.CHAR.FUND.AVGRATINGPESS.M", "RMP.BNY.CHAR.BENCH.AVGRATINGPESS.M"),
        "Holdings": ("RMP.BNY.CHAR.FUND.HOLDINGS.M", "RMP.BNY.CHAR.BENCH.HOLDINGS.M"),
        "Issuer": ("RMP.BNY.CHAR.FUND.ISSUER.M", "RMP.BNY.CHAR.BENCH.ISSUER.M"),
        "Ticker": ("RMP.BNY.CHAR.FUND.TICKER.M", "RMP.BNY.CHAR.BENCH.TICKER.M"),
        "YTM": ("RMP.BNY.CHAR.FUND.YTM.M", "RMP.BNY.CHAR.BENCH.YTM.M"),
        "YTW": ("RMP.BNY.CHAR.FUND.YTW.M", "RMP.BNY.CHAR.BENCH.YTW.M"),
        "WAL": ("RMP.BNY.CHAR.FUND.WAL.M", "RMP.BNY.CHAR.BENCH.WAL.M"),
        "Current yield (%)": ("RMP.BNY.CHAR.FUND.CURYIELD.M", "RMP.BNY.CHAR.BENCH.CURYIELD.M"),
    },
    "CONTRIBUTION TO DURATION (YEARS)": {
        "Malaysia": ("RMP.BNY.DURATION.FUND.MYS.M", "RMP.BNY.DURATION.BENCH.MYS.M"),
        "Thailand": ("RMP.BNY.DURATION.FUND.THA.M", "RMP.BNY.DURATION.BENCH.THA.M"),
        "India": ("RMP.BNY.DURATION.FUND.IND.M", "RMP.BNY.DURATION.BENCH.IND.M"),
        "Indonesia": ("RMP.BNY.DURATION.FUND.IDN.M", "RMP.BNY.DURATION.BENCH.IDN.M"),
        "Colombia": ("RMP.BNY.DURATION.FUND.COL.M", "RMP.BNY.DURATION.BENCH.COL.M"),
        "South Africa": ("RMP.BNY.DURATION.FUND.ZAF.M", "RMP.BNY.DURATION.BENCH.ZAF.M"),
        "Mexico": ("RMP.BNY.DURATION.FUND.MEX.M", "RMP.BNY.DURATION.BENCH.MEX.M"),
        "China": ("RMP.BNY.DURATION.FUND.CHN.M", "RMP.BNY.DURATION.BENCH.CHN.M"),
        "Brazil": ("RMP.BNY.DURATION.FUND.BRA.M", "RMP.BNY.DURATION.BENCH.BRA.M"),
        "Others": ("RMP.BNY.DURATION.FUND.OTHER.M", "RMP.BNY.DURATION.BENCH.OTHER.M"),
    },
    "CURRENCY BREAKDOWN (%)": {
        "MXN": ("RMP.BNY.CURRENCY.FUND.MXN.M", "RMP.BNY.CURRENCY.BENCH.MXN.M"),
        "MYR": ("RMP.BNY.CURRENCY.FUND.MYR.M", "RMP.BNY.CURRENCY.BENCH.MYR.M"),
        "IDR": ("RMP.BNY.CURRENCY.FUND.IDR.M", "RMP.BNY.CURRENCY.BENCH.IDR.M"),
        "THB": ("RMP.BNY.CURRENCY.FUND.THB.M", "RMP.BNY.CURRENCY.BENCH.THB.M"),
        "ZAR": ("RMP.BNY.CURRENCY.FUND.ZAR.M", "RMP.BNY.CURRENCY.BENCH.ZAR.M"),
        "INR": ("RMP.BNY.CURRENCY.FUND.INR.M", "RMP.BNY.CURRENCY.BENCH.INR.M"),
        "BRL": ("RMP.BNY.CURRENCY.FUND.BRL.M", "RMP.BNY.CURRENCY.BENCH.BRL.M"),
        "CZK": ("RMP.BNY.CURRENCY.FUND.CZK.M", "RMP.BNY.CURRENCY.BENCH.CZK.M"),
        "PLN": ("RMP.BNY.CURRENCY.FUND.PLN.M", "RMP.BNY.CURRENCY.BENCH.PLN.M"),
        "CNH": ("RMP.BNY.CURRENCY.FUND.CNH.M", "RMP.BNY.CURRENCY.BENCH.CNH.M"),
        "COP": ("RMP.BNY.CURRENCY.FUND.COP.M", "RMP.BNY.CURRENCY.BENCH.COP.M"),
        "CNY": ("RMP.BNY.CURRENCY.FUND.CNY.M", "RMP.BNY.CURRENCY.BENCH.CNY.M"),
        "RON": ("RMP.BNY.CURRENCY.FUND.RON.M", "RMP.BNY.CURRENCY.BENCH.RON.M"),
        "Others": ("RMP.BNY.CURRENCY.FUND.OTHER.M", "RMP.BNY.CURRENCY.BENCH.OTHER.M"),
    }
}

def _parse_value(value_str):
    """Helper to clean and convert a string value, handling various formats."""
    if value_str is None: return ""
    cleaned_str = str(value_str).strip()
    try:
        return float(cleaned_str)
    except (ValueError, TypeError):
        return cleaned_str

def extract_data_from_pdf(pdf_path: str) -> OrderedDict:
    """Extracts data by finding sections and mapping rows contextually."""
    results = OrderedDict([
        ("date", None),
        ("data", OrderedDict([(header, None) for header in ALL_HEADERS_ORDERED]))
    ])

    try:
        with pdfplumber.open(pdf_path) as pdf:
            full_text = "".join(page.extract_text(x_tolerance=2) or "" for page in pdf.pages)
    except Exception as e:
        print(f"Error opening or reading PDF file: {e}")
        return results

    date_match = re.search(r"AS AT\s+(\d{1,2}\s+\w+\s+\d{4})", full_text, re.IGNORECASE)
    if date_match:
        # Parse date and convert to YYYY-MM format
        from datetime import datetime
        date_str = date_match.group(1).strip()
        try:
            parsed_date = datetime.strptime(date_str, "%d %B %Y")
            results["date"] = parsed_date.strftime("%Y-%m")
        except ValueError:
            # Fallback if parsing fails
            results["date"] = date_str

    value_pattern = r"([-\d\.]+|[A-Z\+]+|N/A|-)"

    section_starts = {}
    for title_regex in [r"PORTFOLIO CHARACTERISTICS", r"CONTRIBUTION TO DURATION \(YEARS\)", r"CURRENCY BREAKDOWN \(%\)"]:
        match = re.search(title_regex, full_text, re.IGNORECASE)
        if match:
            # Store with the original key names from RELATIONSHIP_MAP
            if "PORTFOLIO" in title_regex:
                key = "PORTFOLIO CHARACTERISTICS"
            elif "DURATION" in title_regex:
                key = "CONTRIBUTION TO DURATION (YEARS)"
            elif "CURRENCY" in title_regex:
                key = "CURRENCY BREAKDOWN (%)"
            section_starts[key] = match.start()

    sorted_sections = sorted(section_starts.items(), key=lambda item: item[1])

    for section_title, start_index in sorted_sections:
        # Search in the full text from the section start onwards to handle multi-column layouts
        # where data may appear after the next section header
        section_text = full_text[start_index:]
        section_map = RELATIONSHIP_MAP[section_title]

        for label, (fund_key, bench_key) in section_map.items():
            # Use word boundaries to avoid partial matches and handle spacing better
            # This pattern works better with multi-column PDF layouts
            pattern = re.compile(rf"\b{re.escape(label)}\s+{value_pattern}\s+{value_pattern}", re.IGNORECASE)
            match = pattern.search(section_text)
            if match:
                fund_val_str = match.group(1)
                bench_val_str = match.group(2)
                results["data"][fund_key] = _parse_value(fund_val_str)
                results["data"][bench_key] = _parse_value(bench_val_str)

    return results

def save_to_csv_with_two_headers(data: OrderedDict, output_file: str):
    """Saves data to a CSV with two hardcoded header rows and one data row."""
    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            code_headers = ['Date'] + ALL_HEADERS_ORDERED
            human_headers = ['Date'] + HUMAN_READABLE_HEADERS_ORDERED
            values = [data['date']] + [data['data'].get(key, '') for key in ALL_HEADERS_ORDERED]
            writer.writerow(code_headers)
            writer.writerow(human_headers)
            writer.writerow(values)
        print(f"Successfully saved data to: {output_file}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    import sys
    import os

    pdf_files_to_process = []

    # Accept PDF file path as command line argument
    if len(sys.argv) > 1:
        pdf_files_to_process = [sys.argv[1]]
    else:
        # Default: process ALL PDFs in bn_downloads folder
        download_dir = 'bn_downloads'
        if os.path.exists(download_dir):
            pdf_files = [os.path.join(download_dir, f) for f in os.listdir(download_dir) if f.endswith('.pdf')]
            if pdf_files:
                pdf_files_to_process = pdf_files
                print(f"No PDF specified. Processing all {len(pdf_files)} PDF(s) in {download_dir}:")
                for pdf in pdf_files:
                    print(f"  - {pdf}")
            else:
                print(f"Error: No PDF files found in {download_dir} folder.")
                sys.exit(1)
        else:
            print(f"Error: {download_dir} folder not found. Please provide PDF path as argument.")
            print(f"Usage: python map.py <path_to_pdf>")
            sys.exit(1)

    # Process each PDF file
    for pdf_file_path in pdf_files_to_process:
        print(f"\n{'='*80}")
        print(f"Processing: {pdf_file_path}")
        print(f"{'='*80}")

        try:
            extracted_data = extract_data_from_pdf(pdf_file_path)

            output_csv_file = 'RMP_BNY_DATA.csv'

            if extracted_data["date"]:
                print(f"Successfully extracted data for date: {extracted_data['date']}")
                save_to_csv_with_two_headers(extracted_data, output_csv_file)
            else:
                print("Warning: Could not find a date in the PDF.")
                save_to_csv_with_two_headers(extracted_data, output_csv_file)

        except FileNotFoundError:
            print(f"Error: The file '{pdf_file_path}' was not found.")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n{'='*80}")
    print(f"Completed processing {len(pdf_files_to_process)} PDF(s)")
    print(f"{'='*80}")
