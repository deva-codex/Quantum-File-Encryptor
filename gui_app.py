"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   🖥️ QUANTUM FILE ENCRYPTOR - Cross-Platform GUI                            ║
║                                                                              ║
║   Modern PyQt6 interface for Windows, macOS, and Linux                      ║
║                                                                              ║
║   Install: pip install PyQt6                                                ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import os
from pathlib import Path

# Check PyQt6 availability
try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QPushButton, QLabel, QLineEdit, QFileDialog, QProgressBar,
        QTabWidget, QGroupBox, QCheckBox, QSpinBox, QTextEdit,
        QMessageBox, QFrame, QComboBox, QSplitter
    )
    from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
    from PyQt6.QtGui import QFont, QIcon, QPalette, QColor, QDragEnterEvent, QDropEvent
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    print("PyQt6 not installed. Run: pip install PyQt6")

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent))


class EncryptionWorker(QThread):
    """Background worker for encryption/decryption"""
    progress = pyqtSignal(int, str)  # percent, message
    finished = pyqtSignal(bool, str)  # success, message
    
    def __init__(self, mode: str, file_path: str, key: str, options: dict):
        super().__init__()
        self.mode = mode  # 'encrypt' or 'decrypt'
        self.file_path = file_path
        self.key = key
        self.options = options
    
    def run(self):
        try:
            from encryptor_app import (
                encrypt_file_with_key, decrypt_file_with_key,
                key_to_bytes, generate_key
            )
            
            # Convert key to bytes
            if self.key:
                key_bytes = key_to_bytes(self.key)
            else:
                key_bytes = key_to_bytes(generate_key())
            
            def progress_callback(pct, done, total, eta, msg):
                self.progress.emit(pct, msg)
            
            if self.mode == 'encrypt':
                success, result = encrypt_file_with_key(
                    self.file_path,
                    key_bytes,
                    progress_callback=progress_callback,
                    security_question=self.options.get('security_question'),
                    security_answer=self.options.get('security_answer')
                )
                self.finished.emit(success, result if isinstance(result, str) else str(result))
            else:
                success, result, name = decrypt_file_with_key(
                    self.file_path,
                    key_bytes,
                    progress_callback=progress_callback
                )
                self.finished.emit(success, result if isinstance(result, str) else str(result))
                
        except Exception as e:
            self.finished.emit(False, str(e))


class DropZone(QFrame):
    """Drag-and-drop zone for files"""
    fileDropped = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setMinimumHeight(150)
        self.setStyleSheet("""
            QFrame {
                border: 3px dashed #666;
                border-radius: 15px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a2a3a, stop:1 #1a1a2a);
            }
            QFrame:hover {
                border-color: #00bcd4;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a2a4a, stop:1 #1a1a3a);
            }
        """)
        
        layout = QVBoxLayout(self)
        
        self.icon_label = QLabel("📁")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setFont(QFont("Segoe UI Emoji", 48))
        
        self.text_label = QLabel("Drop file here or click Browse")
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setStyleSheet("color: #aaa; font-size: 14px;")
        
        layout.addWidget(self.icon_label)
        layout.addWidget(self.text_label)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet(self.styleSheet().replace("#666", "#00bcd4"))
    
    def dragLeaveEvent(self, event):
        self.setStyleSheet(self.styleSheet().replace("#00bcd4", "#666"))
    
    def dropEvent(self, event: QDropEvent):
        files = [url.toLocalFile() for url in event.mimeData().urls()]
        if files:
            self.fileDropped.emit(files[0])
        self.setStyleSheet(self.styleSheet().replace("#00bcd4", "#666"))


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔐 Quantum File Encryptor")
        self.setMinimumSize(800, 600)
        self.setup_ui()
        self.apply_dark_theme()
        
        self.current_file = None
        self.worker = None
    
    def apply_dark_theme(self):
        """Apply modern dark theme"""
        self.setStyleSheet("""
            QMainWindow {
                background: #1a1a2e;
            }
            QWidget {
                background: #1a1a2e;
                color: #eee;
                font-family: 'Segoe UI', Arial;
            }
            QGroupBox {
                border: 1px solid #333;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 8px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                color: #00bcd4;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #00bcd4, stop:1 #0097a7);
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #26c6da, stop:1 #00acc1);
            }
            QPushButton:pressed {
                background: #00838f;
            }
            QPushButton:disabled {
                background: #444;
                color: #888;
            }
            QLineEdit {
                background: #2a2a3e;
                border: 1px solid #444;
                border-radius: 6px;
                padding: 8px;
                color: #eee;
            }
            QLineEdit:focus {
                border-color: #00bcd4;
            }
            QProgressBar {
                border: 1px solid #333;
                border-radius: 6px;
                background: #2a2a3e;
                height: 25px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00bcd4, stop:1 #4dd0e1);
                border-radius: 5px;
            }
            QTabWidget::pane {
                border: 1px solid #333;
                border-radius: 8px;
                background: #1a1a2e;
            }
            QTabBar::tab {
                background: #2a2a3e;
                color: #aaa;
                padding: 10px 20px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #00bcd4;
                color: white;
            }
            QCheckBox {
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid #555;
                background: #2a2a3e;
            }
            QCheckBox::indicator:checked {
                background: #00bcd4;
                border-color: #00bcd4;
            }
        """)
    
    def setup_ui(self):
        """Setup the user interface"""
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QLabel("🔐 Quantum File Encryptor")
        header.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("color: #00bcd4; margin-bottom: 10px;")
        layout.addWidget(header)
        
        subtitle = QLabel("Post-Quantum Hybrid Encryption • FIPS 203 ML-KEM-1024 + AES-256-GCM")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(subtitle)
        
        # Tabs
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # Encrypt Tab
        encrypt_tab = QWidget()
        tabs.addTab(encrypt_tab, "🔒 Encrypt")
        self.setup_encrypt_tab(encrypt_tab)
        
        # Decrypt Tab
        decrypt_tab = QWidget()
        tabs.addTab(decrypt_tab, "🔓 Decrypt")
        self.setup_decrypt_tab(decrypt_tab)
        
        # Progress section
        progress_group = QGroupBox("Progress")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888;")
        progress_layout.addWidget(self.status_label)
        
        layout.addWidget(progress_group)
        
        # Footer
        footer = QLabel("Made with ❤️ using post-quantum cryptography")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #555; font-size: 11px; margin-top: 10px;")
        layout.addWidget(footer)
    
    def setup_encrypt_tab(self, tab):
        """Setup encryption tab"""
        layout = QVBoxLayout(tab)
        
        # Drop zone
        self.encrypt_drop = DropZone()
        self.encrypt_drop.fileDropped.connect(self.on_encrypt_file_dropped)
        layout.addWidget(self.encrypt_drop)
        
        # File selection
        file_layout = QHBoxLayout()
        self.encrypt_file_input = QLineEdit()
        self.encrypt_file_input.setPlaceholderText("Select a file to encrypt...")
        file_layout.addWidget(self.encrypt_file_input)
        
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_encrypt_file)
        file_layout.addWidget(browse_btn)
        layout.addLayout(file_layout)
        
        # Key input
        key_group = QGroupBox("Encryption Key")
        key_layout = QVBoxLayout(key_group)
        
        self.encrypt_key_input = QLineEdit()
        self.encrypt_key_input.setPlaceholderText("Enter password or leave empty to generate one...")
        self.encrypt_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        key_layout.addWidget(self.encrypt_key_input)
        
        key_buttons = QHBoxLayout()
        gen_key_btn = QPushButton("🔑 Generate Key")
        gen_key_btn.clicked.connect(self.generate_key)
        key_buttons.addWidget(gen_key_btn)
        
        show_key_btn = QPushButton("👁️ Show/Hide")
        show_key_btn.clicked.connect(self.toggle_key_visibility)
        key_buttons.addWidget(show_key_btn)
        key_layout.addLayout(key_buttons)
        
        layout.addWidget(key_group)
        
        # Security options
        options_group = QGroupBox("Advanced Security")
        options_layout = QVBoxLayout(options_group)
        
        self.split_key_check = QCheckBox("Split Key (Shamir's Secret Sharing)")
        options_layout.addWidget(self.split_key_check)
        
        self.security_q_check = QCheckBox("Add Security Question")
        options_layout.addWidget(self.security_q_check)
        
        self.self_destruct_check = QCheckBox("Self-Destruct After Uses")
        options_layout.addWidget(self.self_destruct_check)
        
        layout.addWidget(options_group)
        
        # Encrypt button
        self.encrypt_btn = QPushButton("🔒 ENCRYPT FILE")
        self.encrypt_btn.setMinimumHeight(50)
        self.encrypt_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.encrypt_btn.clicked.connect(self.start_encryption)
        layout.addWidget(self.encrypt_btn)
    
    def setup_decrypt_tab(self, tab):
        """Setup decryption tab"""
        layout = QVBoxLayout(tab)
        
        # Drop zone
        self.decrypt_drop = DropZone()
        self.decrypt_drop.fileDropped.connect(self.on_decrypt_file_dropped)
        layout.addWidget(self.decrypt_drop)
        
        # File selection
        file_layout = QHBoxLayout()
        self.decrypt_file_input = QLineEdit()
        self.decrypt_file_input.setPlaceholderText("Select an encrypted file (.qenc)...")
        file_layout.addWidget(self.decrypt_file_input)
        
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_decrypt_file)
        file_layout.addWidget(browse_btn)
        layout.addLayout(file_layout)
        
        # Key input
        key_group = QGroupBox("Decryption Key")
        key_layout = QVBoxLayout(key_group)
        
        self.decrypt_key_input = QLineEdit()
        self.decrypt_key_input.setPlaceholderText("Enter the encryption key...")
        self.decrypt_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        key_layout.addWidget(self.decrypt_key_input)
        
        layout.addWidget(key_group)
        
        # Decrypt button
        self.decrypt_btn = QPushButton("🔓 DECRYPT FILE")
        self.decrypt_btn.setMinimumHeight(50)
        self.decrypt_btn.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.decrypt_btn.clicked.connect(self.start_decryption)
        layout.addWidget(self.decrypt_btn)
        
        layout.addStretch()
    
    # Event handlers
    def on_encrypt_file_dropped(self, path):
        self.encrypt_file_input.setText(path)
    
    def on_decrypt_file_dropped(self, path):
        self.decrypt_file_input.setText(path)
    
    def browse_encrypt_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select File to Encrypt")
        if path:
            self.encrypt_file_input.setText(path)
    
    def browse_decrypt_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Encrypted File", 
            filter="Encrypted Files (*.qenc);;All Files (*)"
        )
        if path:
            self.decrypt_file_input.setText(path)
    
    def generate_key(self):
        from encryptor_app import generate_key
        key = generate_key()
        self.encrypt_key_input.setText(key)
        self.encrypt_key_input.setEchoMode(QLineEdit.EchoMode.Normal)
        QMessageBox.information(
            self, "Key Generated",
            f"A secure key has been generated.\n\n"
            f"⚠️ SAVE THIS KEY! You will need it to decrypt your file.\n\n"
            f"Key: {key}"
        )
    
    def toggle_key_visibility(self):
        if self.encrypt_key_input.echoMode() == QLineEdit.EchoMode.Password:
            self.encrypt_key_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.encrypt_key_input.setEchoMode(QLineEdit.EchoMode.Password)
    
    def start_encryption(self):
        file_path = self.encrypt_file_input.text()
        if not file_path or not Path(file_path).exists():
            QMessageBox.warning(self, "Error", "Please select a valid file")
            return
        
        key = self.encrypt_key_input.text()
        
        self.encrypt_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("Encrypting...")
        
        options = {}
        self.worker = EncryptionWorker('encrypt', file_path, key, options)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_encrypt_finished)
        self.worker.start()
    
    def start_decryption(self):
        file_path = self.decrypt_file_input.text()
        if not file_path or not Path(file_path).exists():
            QMessageBox.warning(self, "Error", "Please select a valid encrypted file")
            return
        
        key = self.decrypt_key_input.text()
        if not key:
            QMessageBox.warning(self, "Error", "Please enter the decryption key")
            return
        
        self.decrypt_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("Decrypting...")
        
        self.worker = EncryptionWorker('decrypt', file_path, key, {})
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_decrypt_finished)
        self.worker.start()
    
    def on_progress(self, percent, message):
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)
    
    def on_encrypt_finished(self, success, message):
        self.encrypt_btn.setEnabled(True)
        self.progress_bar.setValue(100 if success else 0)
        
        if success:
            self.status_label.setText("✅ Encryption complete!")
            QMessageBox.information(self, "Success", "File encrypted successfully!")
        else:
            self.status_label.setText(f"❌ Error: {message}")
            QMessageBox.critical(self, "Error", f"Encryption failed:\n{message}")
    
    def on_decrypt_finished(self, success, message):
        self.decrypt_btn.setEnabled(True)
        self.progress_bar.setValue(100 if success else 0)
        
        if success:
            self.status_label.setText("✅ Decryption complete!")
            QMessageBox.information(self, "Success", "File decrypted successfully!")
        else:
            self.status_label.setText(f"❌ Error: {message}")
            QMessageBox.critical(self, "Error", f"Decryption failed:\n{message}")


def main():
    if not PYQT_AVAILABLE:
        print("Error: PyQt6 is required. Install with: pip install PyQt6")
        return 1
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
