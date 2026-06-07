import csv
import os

# Paths
INPUT_CSV = "aapl_us_d.csv"
OUTPUT_CSV = "aapl_us_d_fixed.csv"

def clean_csv(input_path: str, output_path: str):
    with open(input_path, "r", newline="") as infile:
        reader = csv.reader(infile)
        rows = list(reader)

    if not rows:
        raise ValueError("Input CSV is empty")

    # The original file has first header line with 6 columns and a second line with just 'Adj Close'
    # We'll construct a proper header with 7 columns.
    header = rows[0]
    # Ensure header has 6 columns (Date,Open,High,Low,Close,Volume)
    if len(header) != 6:
        raise ValueError(f"Unexpected header length: {header}")
    header.append("Adj Close")
    cleaned_rows = [header]

    i = 1
    while i < len(rows):
        # Skip any empty lines
        if not rows[i] or all(cell.strip() == "" for cell in rows[i]):
            i += 1
            continue
        # Skip the second header line that contains only 'Adj Close'
        if len(rows[i]) == 2 and rows[i][1] == "Adj Close":
            i += 1
            continue
        # The data line with 6 fields
        data_line = rows[i]
        if len(data_line) != 6:
            # If the line already contains 7 fields, assume it's already fixed
            if len(data_line) == 7:
                cleaned_rows.append(data_line)
                i += 1
                continue
            else:
                raise ValueError(f"Unexpected data line length at line {i+1}: {data_line}")
        # Look ahead for the Adj Close line (starts with empty first cell)
        adj_close = ""
        if i + 1 < len(rows):
            next_line = rows[i + 1]
            if len(next_line) == 1 or (len(next_line) == 2 and next_line[0] == ""):
                # The Adj Close value is the last non-empty cell
                adj_close = next_line[-1]
                i += 1  # consume the Adj Close line
        # Append Adj Close to data_line
        data_line.append(adj_close)
        cleaned_rows.append(data_line)
        i += 1

    # Write cleaned CSV
    with open(output_path, "w", newline="") as outfile:
        writer = csv.writer(outfile)
        writer.writerows(cleaned_rows)
    print(f"Cleaned CSV written to {output_path} (rows: {len(cleaned_rows)})")

if __name__ == "__main__":
    clean_csv(INPUT_CSV, OUTPUT_CSV)
