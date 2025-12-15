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

def extract_section_from_text(full_text, section_title):
    """
    Extract a specific section's text block from the full PDF text.
    Returns the text segment for that section.

    Handles multi-column layouts where sections appear side-by-side.
    This function uses section headers as anchors but is aware that data
    can span across multiple visual columns in the PDF layout.
    """
    if section_title == "PORTFOLIO CHARACTERISTICS":
        # Portfolio data appears in right column, spanning from header to Source
        # Includes both early fields (Yield, Duration, etc.) and later fields
        # (Holdings, Ticker, YTM, etc.) that appear mixed with Duration section
        start_match = re.search(r"PORTFOLIO\s+CHARACTERISTICS", full_text, re.IGNORECASE)
        if not start_match:
            return ""

        # End at Source: marker (appears at end of page 2)
        end_match = re.search(r"Source:", full_text[start_match.end():], re.IGNORECASE)
        if end_match:
            return full_text[start_match.end():start_match.end() + end_match.start()]
        else:
            return full_text[start_match.end():]

    elif section_title == "CONTRIBUTION TO DURATION (YEARS)":
        # Duration data appears in middle/right columns, mixed with bond holdings
        # Starts after header, ends before FUND STATISTICS (which is in next column)
        start_match = re.search(r"CONTRIBUTION\s+TO\s+DURATION\s*\(YEARS\)", full_text, re.IGNORECASE)
        if not start_match:
            return ""

        start_pos = start_match.end()

        # In multi-column layout, duration values continue until FUND STATISTICS
        # (which appears in the same horizontal row but different column)
        end_match = re.search(r"FUND\s+STATISTICS", full_text[start_pos:], re.IGNORECASE)
        if end_match:
            section_text = full_text[start_pos:start_pos + end_match.start()]
        else:
            section_text = full_text[start_pos:start_pos + 1500]  # Reasonable limit

        return section_text

    elif section_title == "CURRENCY BREAKDOWN (%)":
        # Currency data spans both before and after FUND STATISTICS marker
        # due to multi-column layout where currencies appear in right column
        # mixed with fund statistics in left column
        start_match = re.search(r"CURRENCY\s+BREAKDOWN\s*\(%\)", full_text, re.IGNORECASE)
        if not start_match:
            return ""

        start_pos = start_match.end()

        # Currency section ends at Source: (true end of data section)
        end_match = re.search(r"Source:", full_text[start_pos:], re.IGNORECASE)
        if end_match:
            return full_text[start_pos:start_pos + end_match.start()]
        else:
            return full_text[start_pos:start_pos + 1500]  # Reasonable limit

    return ""

def _score_match_context(match, section_text, section_title):
    """
    Score a match based on its surrounding context to determine relevance.
    Higher score = more likely to be the correct match for this section.

    This makes extraction order-independent and robust to layout changes.
    """
    # Extract context around the match (100 chars before and after)
    context_start = max(0, match.start() - 100)
    context_end = min(len(section_text), match.end() + 100)
    context = section_text[context_start:context_end].upper()

    score = 0

    # Section-specific scoring based on keyword proximity
    if section_title == "PORTFOLIO CHARACTERISTICS":
        # Positive indicators for portfolio data
        portfolio_keywords = ["FUND", "BENCHMARK", "PERF", "B'MARK", "PORTFOLIO"]
        for keyword in portfolio_keywords:
            if keyword in context:
                score += 5

        # Negative indicators (suggests this is from another section)
        anti_keywords = ["MALAYSIA", "THAILAND", "INDIA", "BRAZIL", "MEXICO",
                        "MXN", "MYR", "IDR", "THB", "GOVT OF"]
        for keyword in anti_keywords:
            if keyword in context:
                score -= 3

    elif section_title == "CONTRIBUTION TO DURATION (YEARS)":
        # Positive indicators for duration data
        duration_keywords = ["MALAYSIA", "THAILAND", "INDIA", "INDONESIA", "BRAZIL",
                           "MEXICO", "COLOMBIA", "SOUTH AFRICA", "CHINA"]
        for keyword in duration_keywords:
            if keyword in context:
                score += 8

        # Negative indicators (currency codes suggest wrong section)
        anti_keywords = ["MXN", "MYR", "IDR", "THB", "INR", "BRL", "CZK",
                        "PLN", "CNH", "COP", "CNY", "RON"]
        for keyword in anti_keywords:
            if keyword in context:
                score -= 5

    elif section_title == "CURRENCY BREAKDOWN (%)":
        # Positive indicators for currency data
        currency_keywords = ["MXN", "MYR", "IDR", "THB", "ZAR", "INR", "BRL",
                           "CZK", "PLN", "CNH", "COP", "CNY", "RON"]
        for keyword in currency_keywords:
            if keyword in context:
                score += 8

        # Negative indicators (country names suggest duration section)
        anti_keywords = ["MALAYSIA", "THAILAND", "INDIA", "INDONESIA", "BRAZIL",
                        "MEXICO", "COLOMBIA"]
        for keyword in anti_keywords:
            if keyword in context:
                score -= 5

        # Special: for "Others", prefer later occurrences in currency section
        # Add position bonus (later in text = higher score)
        score += match.start() // 100  # Small bonus for later position

    return score

def extract_data_from_section_text(section_text, section_title):
    """
    Extract data from a section's text using the relationship map.
    Handles multi-column layouts where values appear after labels.

    Uses content-aware scoring to select the best match when duplicates exist,
    making extraction robust to section reordering and layout changes.
    """
    data = {}

    if section_title not in RELATIONSHIP_MAP:
        return data

    section_map = RELATIONSHIP_MAP[section_title]

    # Pattern to match: Label followed by one or two numeric/special values
    value_pattern = r"([-\d\.]+|[A-Z\+]+|N/A|-)"

    for label, (fund_key, bench_key) in section_map.items():
        # Escape special regex characters in label
        escaped_label = re.escape(label)

        # Try to find: Label Fund_Value Benchmark_Value
        # Using word boundaries and flexible spacing
        # Negative lookbehind to avoid matching section headers like "CONTRIBUTION TO DURATION"
        pattern = re.compile(
            rf"(?<!TO\s)\b{escaped_label}\s+{value_pattern}\s+{value_pattern}",
            re.IGNORECASE
        )

        # Find ALL matches (handles duplicates like "Others")
        all_matches = list(pattern.finditer(section_text))

        if not all_matches:
            # Try alternate pattern: sometimes values are on next line or with different spacing
            alt_pattern = re.compile(
                rf"\b{escaped_label}\s*\n?\s*{value_pattern}\s+{value_pattern}",
                re.IGNORECASE | re.MULTILINE
            )
            all_matches = list(alt_pattern.finditer(section_text))

        if all_matches:
            # Score each match based on context
            best_match = None
            best_score = -999999

            for match in all_matches:
                score = _score_match_context(match, section_text, section_title)

                if score > best_score:
                    best_score = score
                    best_match = match

            if best_match:
                fund_val_str = best_match.group(1)
                bench_val_str = best_match.group(2)

                fund_val = _parse_value(fund_val_str)
                bench_val = _parse_value(bench_val_str)

                if fund_val is not None and fund_val != "":
                    data[fund_key] = fund_val
                if bench_val is not None and bench_val != "":
                    data[bench_key] = bench_val

                # Show score in debug output for transparency
                print(f"    Found: {label} -> Fund={fund_val}, Benchmark={bench_val} [score={best_score}]")

    return data

def extract_data_from_pdf(pdf_path: str) -> OrderedDict:
    """Extracts data by identifying sections in text and mapping contextually."""
    results = OrderedDict([
        ("date", None),
        ("data", OrderedDict([(header, None) for header in ALL_HEADERS_ORDERED]))
    ])

    # Extract full text from PDF
    try:
        with pdfplumber.open(pdf_path) as pdf:
            full_text = "".join(page.extract_text(x_tolerance=2) or "" for page in pdf.pages)
    except Exception as e:
        print(f"Error opening or reading PDF file: {e}")
        return results

    # Extract date
    date_match = re.search(r"AS AT\s+(\d{1,2}\s+\w+\s+\d{4})", full_text, re.IGNORECASE)
    if date_match:
        from datetime import datetime
        date_str = date_match.group(1).strip()
        try:
            parsed_date = datetime.strptime(date_str, "%d %B %Y")
            results["date"] = parsed_date.strftime("%Y-%m")
        except ValueError:
            results["date"] = date_str

    # Process each section
    for section_title in RELATIONSHIP_MAP.keys():
        print(f"\nProcessing section: {section_title}")

        section_text = extract_section_from_text(full_text, section_title)

        if section_text:
            print(f"  Found section text (length: {len(section_text)} chars)")
            section_data = extract_data_from_section_text(section_text, section_title)

            # Merge into results
            for key, value in section_data.items():
                if value is not None and value != "":
                    results["data"][key] = value
        else:
            print(f"  Section not found in PDF text")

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

    # Create output directory if it doesn't exist
    output_dir = 'output'
    os.makedirs(output_dir, exist_ok=True)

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

            # Save to output folder with timestamp
            output_csv_file = os.path.join(output_dir, 'RMP_BNY_DATA.csv')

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
    print(f"Output saved to: {output_dir}/")
    print(f"{'='*80}")
