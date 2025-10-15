"""
BNY Mellon Data Extraction Orchestrator

This script orchestrates the complete workflow:
1. Downloads factsheet PDF from BNY Mellon website (main.py)
2. Extracts data from all PDFs and generates CSV output (map.py)
"""

import subprocess
import sys
import os

def run_script(script_name, description):
    """Run a Python script and handle errors."""
    print(f"\n{'='*80}")
    print(f"{description}")
    print(f"{'='*80}")

    try:
        result = subprocess.run(
            [sys.executable, script_name],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            check=True,
            capture_output=False,
            text=True
        )
        print(f"[SUCCESS] {script_name} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[FAILED] {script_name} failed with exit code {e.returncode}")
        return False
    except Exception as e:
        print(f"[ERROR] Error running {script_name}: {e}")
        return False

def main():
    """Main orchestrator workflow."""
    print("="*80)
    print("BNY MELLON DATA EXTRACTION WORKFLOW")
    print("="*80)

    # Step 1: Download PDF from BNY website
    step1_success = run_script("main.py", "STEP 1: Downloading factsheet PDF from BNY website")

    if not step1_success:
        print("\n[WARNING] PDF download failed. Will attempt to process existing PDFs...")

    # Step 2: Extract data from PDFs and generate CSV
    step2_success = run_script("map.py", "STEP 2: Extracting data from PDFs and generating CSV")

    # Summary
    print(f"\n{'='*80}")
    print("WORKFLOW SUMMARY")
    print(f"{'='*80}")
    print(f"PDF Download:     {'[SUCCESS]' if step1_success else '[FAILED]'}")
    print(f"Data Extraction:  {'[SUCCESS]' if step2_success else '[FAILED]'}")
    print(f"{'='*80}")

    if step2_success:
        print("\n[SUCCESS] Workflow completed successfully!")
        print("  Output file: RMP_BNY_DATA.csv")
        return 0
    else:
        print("\n[FAILED] Workflow completed with errors")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
