from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, 
    QPushButton, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon

import os
import sys

def resource_path(relative_path):
    """ Récupère le chemin absolu vers une ressource, fonctionne pour le dev et PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PiggyPartner - Connexion")
        self.setWindowIcon(QIcon(resource_path("porc.jfif")))  
        self.setFixedSize(300, 150) 
        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Champ Mot de Passe
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password) # Cache les caractères
        self.password_input.setPlaceholderText("Entrez le mot de passe")
        
        form.addRow("Mot de Passe :", self.password_input)

        layout.addLayout(form)

        # Bouton Connexion
        self.btn_login = QPushButton("Se Connecter")
        self.btn_login.clicked.connect(self.check_password)
        layout.addWidget(self.btn_login)

        # Permet de valider avec la touche Entrée
        self.password_input.returnPressed.connect(self.check_password)

    def check_password(self):
        """ Vérifie le mot de passe saisi """
        password = self.password_input.text()
        # MOT DE PASSE EN DUR POUR COMMENCER (À CHANGER !)
        if password == "1234":
            self.accept() # Ferme la fenêtre et renvoie "True" (connexion réussie)
        else:
            QMessageBox.warning(self, "Erreur", "Mot de passe incorrect.")
            self.password_input.clear() # Efface le champ