import os
import re
import pandas as pd

def extract_rxgainerr_from_logs(log_dir, output_file):
    pattern = re.compile(r"(1:rxgainerr5ga\d)=([-\d,]+)")
    data = []
    
    for filename in os.listdir(log_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(log_dir, filename)
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
                #print(content)
                matches = pattern.findall(content)
                #print(matches)
                for match in matches:
                    nom_gain, values = match
                    values_list = values.split(",")
                    if len(values_list) == 4:  # Ensure exactly 4 measurements
                        row = [filename, nom_gain] + values_list
                        data.append(row)
    
    # Define column names
    columns = ["nom_fichier", "nom_gain", "mesure_1", "mesure_2", "mesure_3", "mesure_4"]
    
    # Create DataFrame and save to Excel
    df = pd.DataFrame(data, columns=columns)
    df.to_excel(output_file, index=False)

# Example usage
log_directory = "./gains"  # Change this to the directory containing log files
output_excel = "rxgainerr_data.xlsx"
extract_rxgainerr_from_logs(log_directory, output_excel)
print(f"Data extracted and saved to {output_excel}")
