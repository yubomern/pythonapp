import pandas as pd
from PyQt5.QtWidgets import QApplication, QFileDialog, QMessageBox
import sys

# Function to parse the input data
def parse_measurements(file_path):
    data = {
        "Nom": [],
        "Measurement": [],
        "Unit": [],
        "LowerLimit": [],
        "HigherLimit": [],
        "Description": []
    }
    
    with open(file_path, 'r') as file:
        for line in file:
            if line.strip():  # Skip empty lines
                parts = line.split(' ')
                name = parts[1]
                measurement = parts[3]
                unit = parts[5]
                lower_limit = parts[7]
                higher_limit = parts[9]
                description = ' '.join(parts[11:])  # Join the rest as description
                
                # Append data to the dictionary
                data["Nom"].append(name)
                data["Measurement"].append(measurement)
                data["Unit"].append(unit)
                data["LowerLimit"].append(lower_limit)
                data["HigherLimit"].append(higher_limit)
                data["Description"].append(description)

    return data

# Function to write data to an Excel file
def write_to_excel(data, output_file):
    # Create a DataFrame
    df = pd.DataFrame(data)
    
    # Filter the DataFrame for specific descriptions
    filtered_df = df[df['Description'].str.contains('PER|EVM|POWER', case=False)]
    
    # Write to Excel
    filtered_df.to_excel(output_file, index=False)

def main():
    app = QApplication(sys.argv)

    # Open file dialog to select input file
    input_file, _ = QFileDialog.getOpenFileName(None, "Select Input File", "", "Text Files (*.txt);;All Files (*)")
    
    if not input_file:
        QMessageBox.warning(None, "Warning", "No file selected!")
        return

    output_file, _ = QFileDialog.getSaveFileName(None, "Save Output File", "output.xlsx", "Excel Files (*.xlsx);;All Files (*)")
    
    if not output_file:
        QMessageBox.warning(None, "Warning", "No output file specified!")
        return

    # Parse and write to Excel
    measurements_data = parse_measurements(input_file)
    write_to_excel(measurements_data, output_file)
    
    QMessageBox.information(None, "Success", f"Data has been written to {output_file}")

if __name__ == "__main__":
    main()