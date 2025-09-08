import sys
import subprocess
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QProgressBar

# Thread class to handle the ping operation in the background
class PingThread(QThread):
    ping_result = pyqtSignal(str)
    
    def __init__(self, target_ip):
        super().__init__()
        self.target_ip = target_ip

    def run(self):
        # Run the ping command indefinitely and process the output
        ping_process = subprocess.Popen(['ping', self.target_ip, '-t'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        while True:
            output = ping_process.stdout.readline()
            if output == b'' and ping_process.poll() is not None:
                break
            if output:
                self.ping_result.emit(output.decode('utf-8'))

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle('LitePoint Automation')
        self.setGeometry(100, 100, 600, 400)

        # Flags to indicate frequency bands
        self.flag_2G = False
        self.flag_5G = False
        self.flag_6G = False
        
        # Initialize the layout and widgets
        self.init_ui()

    def init_ui(self):
        # Create a central widget and layout
        central_widget = QWidget(self)
        layout = QVBoxLayout(central_widget)
        
        # Labels to display status
        self.status_label = QLabel('Status: Not Started', self)
        layout.addWidget(self.status_label)
        
        self.ping_label = QLabel('Ping Status: Waiting...', self)
        layout.addWidget(self.ping_label)

        # Progress bar to show the task progress
        self.progress_bar = QProgressBar(self)
        layout.addWidget(self.progress_bar)

        # Start button
        self.start_button = QPushButton('Start Process', self)
        self.start_button.clicked.connect(self.start_process)
        layout.addWidget(self.start_button)

        # Set layout and central widget
        self.setCentralWidget(central_widget)

    def start_process(self):
        self.status_label.setText("Status: Running...")

        # Start the PingThread to ping the target IP address
        self.ping_thread = PingThread('192.168.5.1')
        self.ping_thread.ping_result.connect(self.update_ping_status)
        self.ping_thread.start()

        # Set the flags for the frequency bands
        self.flag_2G = True
        self.flag_5G = True
        self.flag_6G = True
        
        # Sequential process for each frequency band
        self.run_sequential_tasks()

    def run_sequential_tasks(self):
        self.progress_bar.setValue(0)

        # Task for 2GHz
        if self.flag_2G:
            self.status_label.setText("Running task for 2GHz...")
            self.run_task_for_band('2GHz', r"C:\LitePoint\IQfact_plus\IQfact+_BRCM_6710_Telnet_4.0.04_Lock\bin_Safran")
            self.flag_2G = False  # Mark 2GHz task as completed
            self.progress_bar.setValue(33)

        # Task for 5GHz
        if self.flag_5G:
            self.status_label.setText("Running task for 5GHz...")
            self.run_task_for_band('5GHz', r"C:\LitePoint\IQfact_plus\IQfact+_BRCM_6715_Telnet_4.0.0.4_Lock\bin-safran-5G")
            self.flag_5G = False  # Mark 5GHz task as completed
            self.progress_bar.setValue(66)

        # Task for 6GHz
        if self.flag_6G:
            self.status_label.setText("Running task for 6GHz...")
            self.run_task_for_band('6GHz', r"C:\LitePoint\IQfact_plus\IQfact+_BRCM_6715_Telnet_4.0.0.4_Lock\bin-safran-6G")
            self.flag_6G = False  # Mark 6GHz task as completed
            self.progress_bar.setValue(100)

        self.status_label.setText("Process Completed!")

    def run_task_for_band(self, band, path):
        # Run the script for the corresponding frequency band
        print(f"Running task for {band} at path: {path}...")
        
        # Simulating a process for each frequency band (e.g., executing the command or script)
        try:
            process = subprocess.Popen([path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate()

            # Check for any output or errors
            if process.returncode == 0:
                print(f"{band} test completed successfully.")
            else:
                print(f"Error occurred while running {band} test: {stderr.decode('utf-8')}")
        except Exception as e:
            print(f"Failed to run task for {band}: {str(e)}")
        
        # Simulate some delay for each task (e.g., waiting for the test to complete)
        import time
        time.sleep(2)

    def update_ping_status(self, output):
        self.ping_label.setText(f'Ping Status: {output.strip()}')

# Run the application
if __name__ == '__main__':
    app = QApplication(sys.argv)
    with open("style.qss", "r") as f:
        app.setStyleSheet(f.read())
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
