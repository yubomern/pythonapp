# -*- coding: utf-8 -*-
"""
Log Parser - Drag & Drop (PyQt5, single file, with QSS)
- Drop multiple .log files
- Optional: load an INI to override Substrings section
- Processes using embedded parsing functions (from your original script)
- Writes <input>.log_results.txt next to chosen output folder
"""

import sys
import os
import re
import configparser
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QTextEdit,
    QFileDialog, QListWidget, QHBoxLayout, QMessageBox, QProgressBar
)
from PyQt5.QtCore import Qt

# =========================
# Parsing Logic (yours)
# =========================

Substrings = {
    '  ': ' ',
    'VERIFY': 'TX',
    ' ': '_',
    '-': '',
    'EVM_': '',
    'MASK_': '',
    'SPECTRUM_': '',
    'EHT_MU_': '',
    'TEST_': '',
    'IMPLICIT': 'IMP',
    'BEAMFORMING': 'BMF',
    'CALIBRATION': 'CAL',
    'POWER_': '',
    'PER': 'RX',
    'HE_SU_': '',
    'TX_TX_': 'TX_',
    'RX_TX_': '',
    'VERIFICATION_': '',
    'DSSS1_': 'S1_',
    '_ANT': '_T',
}

def read_substrings_from_ini(file_path):
    config = configparser.ConfigParser()
    config.read(file_path)
    substrings = {}
    if 'Substrings' in config:
        for key in config['Substrings']:
            # keep your behavior: keys in ini written with underscores map to spaces
            substrings[key.replace('_', ' ')] = config['Substrings'][key]
    return substrings

def extract_sections(filename):
    sections = []
    current_section_lines = []
    section_name = []

    with open(filename, 'r', encoding='utf-8', errors='ignore') as file:
        for line in file:
            match = re.match(r'^(\d+\..*?)_{3,}', line)
            if match:
                if current_section_lines:
                    sections.append(''.join(current_section_lines))
                    current_section_lines = []
                current_section_lines.append(line)
                section_title = match.group(1).strip()
                section_name.append(section_title)
            else:
                current_section_lines.append(line)
        if current_section_lines:
            sections.append(''.join(current_section_lines))
    return sections, section_name

def split_Name(text):
    ant_index = text.find("ANT")
    if ant_index == -1:
        return text, text
    i = ant_index + 3
    while i < len(text) and text[i].isdigit():
        i += 1
    name = text[:i]
    description = text[i+1:]
    return name, description

def remove_substrings(input_string):
    for substring, replacesubstring in Substrings.items():
        input_string = input_string.replace(substring, replacesubstring)
    return input_string

def extract_measurements(section_content, Section_Name):
    measurements = []
    lines = section_content.splitlines()
    for line in lines:
        match = re.match(r'^([\w\s]+)\s+:\s+([-+]?\d*\.?\d+)\s+([\w%]+)\s+\((.*?)\)', line)
        if match:
            measurement_name = lines[0]
            measurement_name = measurement_name.split(' _')[0]
            measurement_name = measurement_name.replace('.', '_')
            measurement_name = remove_substrings(measurement_name)

            Descreption = match.group(1).strip()
            value = match.group(2).strip()
            unit = match.group(3).strip()
            limits = match.group(4).strip()

            lower_limit = None
            higher_limit = None

            limit_match = re.match(r'\s*(-?\d+(\.\d+)?)?\s*,?\s*(-?\d+(\.\d+)?)?\s*', limits)
            if limit_match:
                lower_limit_str = limit_match.group(1)
                higher_limit_str = limit_match.group(3)

                if lower_limit_str or higher_limit_str:
                    if lower_limit_str:
                        lower_limit = float(lower_limit_str)
                    else:
                        if unit == '%':
                            lower_limit = 0
                        else:
                            lower_limit = -999

                    if higher_limit_str:
                        higher_limit = float(higher_limit_str)
                    else:
                        if unit == '%':
                            higher_limit = 100
                        else:
                            higher_limit = 999

                    if float(higher_limit) == float(0):
                        higher_limit = 100

                    measurements.append(
                        f"Nom: {measurement_name} Mesurement: {value} Unit: {unit} "
                        f"LowerLimit: {lower_limit}, HigherLimit: {higher_limit}, Descreption: {Descreption}"
                    )
    return measurements

def contains_measurement(line):
    pattern = r'\([-+]?\d*\.?\d+,\s*[-+]?\d*\.?\d+\)'
    return re.match(pattern, line) is not None

def filter_sections_with_measurements(sections, section_names):
    filtered_sections = []
    filtered_names = []
    for section, name in zip(sections, section_names):
        lines = section.splitlines()
        for line in lines:
            if contains_measurement(line):
                filtered_sections.append(section)
                filtered_names.append(name)
                break
    return filtered_sections, filtered_names

def Check_failed(section_name, sections):
    error = ''
    index = 0
    for section, name in zip(sections, section_name):
        lines = section.splitlines()
        index = index + 1
        for line in lines:
            failed1 = line.find('--- [Failed]  :')
            failed2 = line.find(')  --- [Failed]')
            failed3 = line.find('TEST KO') or line.find("Erreur Retour")
            if failed1 >= 0:
                error = str(line.split(':')[1] + ' : ' + name)
                break
            if failed2 >= 0:
                error = str(line.split(':')[0].strip() + ' : ' + name)
                break
            if failed3 >= 0:
                error = str(line.split(" "))
                break
        if error != '':
            break
    return error

def Check_Passed(filename):
    with open(filename, 'r', encoding='utf-8', errors='ignore') as file:
        for line in file:
            if line.find('*  P A S S  *') != -1:
                return 1
        return -1

def extract_first_failed_test(filename):
    with open(filename, 'r', encoding='utf-8', errors='ignore') as file:
        for line in file:
            try:
                if line.find('s         --- [Failed]') >= 0:
                    line = line.split('    ')[0]
                    line = line.replace(' ', '_')
                    return str(line)
                elif line.find('Erreur') >= 0 or line.find('Erreur Retour DLL SCProduction') >= 0:
                    msg = [ms_ for ms_ in line.split(" ")]
                    line = str(" ".join(msg[1:18]))
                    return line
                elif line.find("Enregistrement passage KO") >= 0:
                    msg = [ms_ for ms_ in line.split(" ")]
                    line = str(" ".join(msg[1:]))
                    return line
                elif line.find("Up KO") >= 0:
                    msg = [ms_ for ms_ in line.split(" ")]
                    line = str(" ".join(msg[1:]))
                    return line
                elif line.find("PASSAGE KO") >= 0:
                    msg = [ms_ for ms_ in line.split(" ")]
                    line = str(" ".join(msg[2:4]))
                    return line
                elif line.find("DHCP KO") >= 0:
                    msg = line.split(" ")
                    return str(" ".join(msg[1:-1]))
            except Exception as ex:
                return str(ex)
    return ''

# =========================
# PyQt5 GUI
# =========================

EMBEDDED_QSS = """
* { font-family: 'Segoe UI', Arial; font-size: 12px; }
QWidget { background: #0f172a; color: #e2e8f0; }
QLabel#DropArea {
    border: 2px dashed #475569; border-radius: 12px; padding: 28px;
    color: #cbd5e1; background: #111827;
}
QLabel#DropArea:hover { border-color: #94a3b8; background: #0b1220; }
QPushButton {
    background: #1f2937; border: 1px solid #334155; border-radius: 10px; padding: 8px 12px;
}
QPushButton:hover { background: #2b3646; }
QPushButton:pressed { background: #334155; }
QListWidget, QTextEdit {
    background: #0b1220; border: 1px solid #334155; border-radius: 10px;
}
QProgressBar {
    border: 1px solid #334155; border-radius: 8px; text-align: center; background: #0b1220;
}
QProgressBar::chunk { background: #2563eb; border-radius: 6px; }
"""

class LogParserApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Log Parser - Drag & Drop")
        self.setGeometry(200, 200, 820, 560)

        self.output_folder = os.getcwd()
        self.ini_path = None

        # Layouts
        root = QVBoxLayout()
        top_row = QHBoxLayout()
        btn_row = QHBoxLayout()

        # Drop area
        self.drop_label = QLabel("👉 Déposez vos fichiers .log ici\n(ou utilisez 'Ajouter fichiers…')", self)
        self.drop_label.setObjectName("DropArea")
        self.drop_label.setAlignment(Qt.AlignCenter)
        root.addWidget(self.drop_label)

        # File list + progress
        self.file_list = QListWidget()
        root.addWidget(self.file_list)

        self.progress = QProgressBar()
        self.progress.setMinimum(0)
        self.progress.setMaximum(100)
        self.progress.setValue(0)
        root.addWidget(self.progress)

        # Buttons
        self.add_btn = QPushButton("Ajouter fichiers…")
        self.add_btn.clicked.connect(self.add_files_dialog)
        btn_row.addWidget(self.add_btn)

        self.output_btn = QPushButton("Choisir dossier sortie…")
        self.output_btn.clicked.connect(self.select_output_folder)
        btn_row.addWidget(self.output_btn)

        self.ini_btn = QPushButton("Charger INI (Substrings)…")
        self.ini_btn.clicked.connect(self.load_ini)
        btn_row.addWidget(self.ini_btn)

        self.run_btn = QPushButton("Traiter les fichiers")
        self.run_btn.clicked.connect(self.process_files)
        btn_row.addWidget(self.run_btn)

        root.addLayout(btn_row)

        # Log area
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        root.addWidget(self.text_area)

        self.setLayout(root)
        self.setAcceptDrops(True)

    # ---- DnD ----
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        added = 0
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path.lower().endswith(".log"):
                self.file_list.addItem(file_path)
                added += 1
        if added:
            self.log(f"➕ {added} fichier(s) ajouté(s) par glisser-déposer.")

    # ---- Dialogs ----
    def add_files_dialog(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Sélectionner fichiers log", "", "Logs (*.log);;Tous (*.*)")
        for f in files:
            self.file_list.addItem(f)
        if files:
            self.log(f"➕ {len(files)} fichier(s) ajouté(s).")

    def select_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Sélectionner le dossier de sortie", self.output_folder)
        if folder:
            self.output_folder = folder
            self.log(f"📁 Dossier de sortie: {self.output_folder}")

    def load_ini(self):
        path, _ = QFileDialog.getOpenFileName(self, "Charger INI (section [Substrings])", "", "INI (*.ini);;Tous (*.*)")
        if not path:
            return
        try:
            overrides = read_substrings_from_ini(path)
            if overrides:
                # Update global Substrings in-place to keep your behavior
                Substrings.clear()
                Substrings.update(overrides)
                self.ini_path = path
                self.log(f"🧩 INI chargé ({path}). {len(Substrings)} remplacements actifs.")
            else:
                QMessageBox.information(self, "INI vide", "Aucune section [Substrings] trouvée.\nLes remplacements par défaut restent actifs.")
        except Exception as ex:
            QMessageBox.critical(self, "Erreur INI", f"Impossible de charger le fichier INI:\n{ex}")

    # ---- Processing ----
    def process_files(self):
        count = self.file_list.count()
        if count == 0:
            QMessageBox.information(self, "Aucun fichier", "Ajoutez des fichiers .log à traiter.")
            return

        self.text_area.clear()
        self.progress.setValue(0)
        self.progress.setMaximum(count)

        processed_ok = 0
        for i in range(count):
            file_path = self.file_list.item(i).text()
            output_file = os.path.join(
                self.output_folder,
                os.path.basename(file_path) + "_results.txt"
            )

            try:
                passed = int(Check_Passed(file_path))
                sections, section_name = extract_sections(file_path)

                if passed == -1:
                    error = Check_failed(section_name, sections)
                    if error:
                        self.log(f"⚠️ Failed: {error}")

                results = []
                for name, section in zip(section_name, sections):
                    measurements = extract_measurements(section, name)
                    results.extend(measurements)

                failed = extract_first_failed_test(file_path)

                with open(output_file, "w", encoding="utf-8") as f:
                    for res in results:
                        f.write(res + "\n")
                    if failed:
                        f.write("FAILED : " + str(failed) + "\n")

                self.log(f"✅ Traité: {file_path}\n   → Sortie: {output_file}")
                processed_ok += 1

            except Exception as ex:
                self.log(f"❌ Erreur avec {file_path}: {str(ex)}")

            self.progress.setValue(i + 1)
            QApplication.processEvents()

        self.log(f"\n🏁 Terminé. {processed_ok}/{count} fichier(s) traité(s) avec succès.")

    # ---- Utils ----
    def log(self, message: str):
        self.text_area.append(message)


def load_qss(app: QApplication, external_qss_path: str = None):
    """
    Load QSS from external file if provided and exists,
    otherwise fall back to embedded dark theme.
    """
    qss = EMBEDDED_QSS
    if external_qss_path and os.path.isfile(external_qss_path):
        try:
            with open(external_qss_path, 'r', encoding='utf-8') as f:
                qss = f.read()
        except Exception:
            pass
    app.setStyleSheet(qss)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    load_qss(app)  # or load_qss(app, "style.qss") if you create a separate file
    window = LogParserApp()
    window.show()
    sys.exit(app.exec_())
