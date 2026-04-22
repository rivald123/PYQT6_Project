from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, 
    QDateEdit, QComboBox, QDoubleSpinBox, QPushButton
)
from PyQt6.QtCore import QDate

class AddExpenseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nouvelle Dépense")
        self.setModal(True) # Bloque la fenêtre principale tant qu'on n'a pas fini

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Champs du formulaire
        self.date_input = QDateEdit(QDate.currentDate())
        self.date_input.setCalendarPopup(True) # Affiche un petit calendrier
        
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Ex: Achat de porcelets")
        
        self.montant_input = QDoubleSpinBox()
        self.montant_input.setRange(0, 10000000)
        self.montant_input.setSuffix(" FCFA")
        
        self.payeur_input = QComboBox()
        self.payeur_input.addItems(["Rivaldo", "Annie"])

        # Ajout au formulaire
        form.addRow("Date :", self.date_input)
        form.addRow("Désignation :", self.desc_input)
        form.addRow("Montant :", self.montant_input)
        form.addRow("Payé par :", self.payeur_input)

        layout.addLayout(form)

        # Bouton Valider
        self.btn_save = QPushButton("Enregistrer")
        self.btn_save.clicked.connect(self.accept) # Ferme et renvoie "True"
        layout.addWidget(self.btn_save)
    
    def set_data(self, date_str, desc, montant, payeur):
        self.date_input.setDate(QDate.fromString(date_str, "dd-MM-yyyy"))
        self.desc_input.setText(desc)
        self.montant_input.setValue(float(montant.replace(" FCFA", "")))
        self.payeur_input.setCurrentText(payeur)

    def get_data(self):
        """Récupère les données saisies"""
        return (
            self.date_input.date().toString("dd-MM-yyyy"),
            self.desc_input.text(),
            self.montant_input.value(),
            self.payeur_input.currentText()
        )