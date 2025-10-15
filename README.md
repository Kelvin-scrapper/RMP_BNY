# BNY Mellon Factsheet Data Extraction

Automated pipeline for downloading BNY Mellon fund factsheet PDFs and extracting structured data into standardized CSV format.

## Overview

This project automates the complete workflow:
1. Downloads factsheet PDF from BNY Mellon website
2. Extracts fund data from PDF (Portfolio Characteristics, Contribution to Duration, Currency Breakdown)
3. Outputs structured CSV with consistent column order and format

## Project Structure

```
RMP_BNY/
├── orchestrator.py          # Main workflow orchestrator
├── main.py                  # PDF download automation (Selenium)
├── map.py                   # PDF data extraction and CSV generation
├── requirements.txt         # Python dependencies
├── bn_downloads/           # PDF download directory
└── RMP_BNY_DATA.csv        # Output CSV file
```

## Requirements

- Python 3.8+
- Google Chrome browser
- Internet connection

## Installation

1. Clone or download this repository

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start (Recommended)

Run the complete workflow with one command:

```bash
python orchestrator.py
```

This will:
- Download the latest factsheet PDF from BNY Mellon website
- Extract all data from PDFs in `bn_downloads/` folder
- Generate `RMP_BNY_DATA.csv` with standardized output

### Individual Components

**Download PDF only:**
```bash
python main.py
```
- Downloads factsheet to `bn_downloads/factsheet.pdf`
- Runs in headless mode by default
- Handles jurisdiction popup (Luxembourg - Intermediary)

**Extract data from existing PDFs:**
```bash
python map.py
```
- Processes all PDFs in `bn_downloads/` folder
- Generates `RMP_BNY_DATA.csv`

**Process specific PDF:**
```bash
python map.py path/to/your/file.pdf
```

## Output Format

The script generates `RMP_BNY_DATA.csv` with:

- **Two header rows:**
  - Row 1: Systematic codes (e.g., `RMP.BNY.CHAR.FUND.YIELD.M`)
  - Row 2: Human-readable descriptions (e.g., `Portfolio Characteristics: Fund: Yield`)

- **Data row:** Extracted values from PDF

- **Date format:** YYYY-MM (e.g., `2025-09`)

### Column Structure

The output always maintains the same column order:

1. **Date** - Report date in YYYY-MM format
2. **Portfolio Characteristics** (Fund & Benchmark):
   - Yield, Spread to Government, Spread to Libor, Duration, Spread duration, Maturity, Average Coupon, Holdings, Issuer, Ticker, YTM, YTW, WAL, Current yield
3. **Contribution to Duration** (Fund & Benchmark):
   - Malaysia, Thailand, India, Indonesia, Colombia, South Africa, Mexico, China, Brazil, Others
4. **Currency Breakdown** (Fund & Benchmark):
   - MXN, MYR, IDR, THB, ZAR, INR, BRL, CZK, PLN, CNH, COP, CNY, RON, Others

**Important:** Column order is guaranteed to remain consistent even if future PDFs lack certain fields (missing values will be empty strings).

## Configuration

### main.py - PDF Download Settings

Edit `main.py` to customize:

```python
# Target URL
TARGET_URL = "https://www.bny.com/investments/lu/en/intermediary/fund/..."

# Headless mode (True = no browser window, False = show browser)
HEADLESS_MODE = True

# Download directory
DOWNLOAD_DIR = os.path.join(os.getcwd(), "bn_downloads")
```

### map.py - Data Mapping

The extraction is controlled by:

- `ALL_HEADERS_ORDERED` - Defines systematic code column order
- `HUMAN_READABLE_HEADERS_ORDERED` - Defines human-readable header order
- `RELATIONSHIP_MAP` - Maps PDF field names to output codes

## Technical Details

### Robust Extraction Features

1. **Order-Independent Extraction:**
   - Tables can appear in any order in the PDF
   - Fields can appear in any order within tables
   - Uses dynamic section detection via regex

2. **Multi-Column PDF Layout Handling:**
   - Handles complex PDF layouts where data spans multiple columns
   - Uses word boundary matching to avoid partial matches

3. **Missing Data Handling:**
   - If a field is not found in the PDF, outputs empty string
   - Column structure remains consistent regardless of missing data

4. **Date Parsing:**
   - Automatically converts "30 SEPTEMBER 2025" to "2025-09"
   - Handles various date formats gracefully

### Technologies Used

- **Selenium + Undetected ChromeDriver:** Web automation for PDF download
- **pdfplumber:** PDF text extraction
- **Regex:** Pattern matching for data extraction
- **OrderedDict:** Maintains consistent column order

## Troubleshooting

**Browser/ChromeDriver Issues:**
- Ensure Google Chrome is installed
- Undetected-chromedriver will auto-download compatible driver version

**PDF Not Downloading:**
- Check internet connection
- Verify TARGET_URL is accessible
- Try setting `HEADLESS_MODE = False` to see browser actions

**Data Extraction Errors:**
- Ensure PDF is in `bn_downloads/` folder
- Check PDF has the expected sections (PORTFOLIO CHARACTERISTICS, CONTRIBUTION TO DURATION, CURRENCY BREAKDOWN)
- Review extraction logs for specific errors

**Missing Data in CSV:**
- Some fields may not exist in all PDFs (will show as empty)
- Check PDF manually to verify field exists
- Review `RELATIONSHIP_MAP` in map.py for field name mapping

## Future Enhancements

- Support for additional BNY Mellon funds
- Historical data tracking (append mode)
- Email notifications on completion
- Data validation and quality checks

## License

Internal use only.

## Contact

For questions or issues, please contact the development team.
