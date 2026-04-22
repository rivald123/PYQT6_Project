import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QTableWidget, QTableWidgetItem,
    QLabel, QPushButton, QFrame, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QFont, QColor
from database import DatabaseManager
from add_expense_dialog import AddExpenseDialog
from login_window import LoginWindow
import os


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# ─── Palette de couleurs (calquée sur l'image) ───────────────────────────────
BLUE_DARK   = "#1a3a5c"   # En-tête Rivaldo
GOLD_DARK   = "#7a6a1a"   # En-tête Total
GREEN_DARK  = "#2d4a1e"   # En-tête Annie
BLUE_LIGHT  = "#dce8f5"   # Fond carte Rivaldo
GOLD_LIGHT  = "#fdf6dc"   # Fond carte Total
GREEN_LIGHT = "#e8f5e0"   # Fond carte Annie
HEADER_BG   = "#2c3e50"   # En-têtes colonnes tableau
ROW_ODD     = "#f7fafd"
ROW_EVEN    = "#ffffff"
ALERT_BG    = "#3b2a1a"   # Bannière alerte (brun foncé)
ALERT_FG    = "#f5c842"   # Texte alerte jaune

BADGE_RIVALDO_BG = "#1a3a5c"
BADGE_RIVALDO_FG = "#ffffff"
BADGE_ANNIE_BG   = "#2d4a1e"
BADGE_ANNIE_FG   = "#ffffff"
# ─────────────────────────────────────────────────────────────────────────────


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.setWindowTitle("PiggyPartner - Gestion d'Élevage")
        self.setWindowIcon(QIcon(resource_path("porc.jfif")))
        self.resize(1100, 650)

        # Fond global gris très clair
        self.setStyleSheet("QMainWindow { background-color: #f0f2f5; }")

        self.central_widget = QWidget()
        self.central_widget.setStyleSheet("background-color: #f0f2f5;")
        self.setCentralWidget(self.central_widget)
        self.layout_principal = QVBoxLayout(self.central_widget)
        self.layout_principal.setSpacing(10)
        self.layout_principal.setContentsMargins(16, 16, 16, 16)

        # 1. Titre
        self.setup_title()

        # 2. Cartes de résumé
        self.setup_header()

        # 3. Bannière solde
        self.lbl_solde = QLabel("")
        self.lbl_solde.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_solde.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.lbl_solde.setStyleSheet(
            f"background-color: {ALERT_BG}; color: {ALERT_FG};"
            "border-radius: 6px; padding: 8px;"
        )
        self.lbl_solde.hide()
        self.layout_principal.addWidget(self.lbl_solde)

        # 4. Tableau
        self.table = QTableWidget()
        self.setup_table()
        self.layout_principal.addWidget(self.table)

        # 5. Boutons d'action
        layout_boutons = QHBoxLayout()
        layout_boutons.setSpacing(8)

        btn_style_base = (
            "QPushButton {"
            "  font-family: 'Segoe UI'; font-size: 13px; font-weight: bold;"
            "  border-radius: 6px; padding: 8px 20px;"
            "  border: none;"
            "}"
        )

        self.btn_ajouter = QPushButton("＋  Ajouter")
        self.btn_ajouter.setStyleSheet(
            btn_style_base +
            "QPushButton { background-color: #1a3a5c; color: white; }"
            "QPushButton:hover { background-color: #24527a; }"
        )

        self.btn_modifier = QPushButton("✏  Modifier la sélection")
        self.btn_modifier.setStyleSheet(
            btn_style_base +
            "QPushButton { background-color: #7a6a1a; color: white; }"
            "QPushButton:hover { background-color: #a08c22; }"
        )

        self.btn_supprimer = QPushButton("🗑  Supprimer la sélection")
        self.btn_supprimer.setStyleSheet(
            btn_style_base +
            "QPushButton { background-color: #c0392b; color: white; }"
            "QPushButton:hover { background-color: #e74c3c; }"
        )

        layout_boutons.addWidget(self.btn_ajouter)
        layout_boutons.addWidget(self.btn_modifier)
        layout_boutons.addStretch()
        layout_boutons.addWidget(self.btn_supprimer)
        self.layout_principal.addLayout(layout_boutons)

        # Connexions
        self.btn_ajouter.clicked.connect(self.ouvrir_formulaire)
        self.btn_modifier.clicked.connect(self.modifier_selection)
        self.btn_supprimer.clicked.connect(self.supprimer_selection)

        self.charger_donnees()

    # ── Titre ─────────────────────────────────────────────────────────────────
    def setup_title(self):
        lbl = QLabel("🐷  ÉLEVAGE PORCIN — SUIVI DES DÉPENSES PARTAGÉES")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        lbl.setStyleSheet(
            "color: #1a1a2e; background: transparent; padding: 6px 0;"
        )
        self.layout_principal.addWidget(lbl)

        sub = QLabel("Association Rivaldo NINTEDEM & Annie NINTEDEM  |  Partage 50 / 50")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setFont(QFont("Segoe UI", 9))
        sub.setStyleSheet("color: #666; background: transparent;")
        self.layout_principal.addWidget(sub)

    # ── Cartes résumé ─────────────────────────────────────────────────────────
    def setup_header(self):
        layout_header = QHBoxLayout()
        layout_header.setSpacing(12)

        self.card_rivaldo = self._create_stat_card(
            "RIVALDO NINTEDEM", "Total payé par Rivaldo",
            BLUE_DARK, BLUE_LIGHT
        )
        self.lbl_rivaldo_val = self.card_rivaldo.findChild(QLabel, "val_label")

        self.card_total = self._create_stat_card(
            "TOTAL DES DÉPENSES", "Montant total engagé",
            GOLD_DARK, GOLD_LIGHT
        )
        self.lbl_total_val = self.card_total.findChild(QLabel, "val_label")

        self.card_annie = self._create_stat_card(
            "ANNIE NINTEDEM", "Total payé par Annie",
            GREEN_DARK, GREEN_LIGHT
        )
        self.lbl_annie_val = self.card_annie.findChild(QLabel, "val_label")

        layout_header.addWidget(self.card_rivaldo)
        layout_header.addWidget(self.card_total)
        layout_header.addWidget(self.card_annie)
        self.layout_principal.addLayout(layout_header)

    def _create_stat_card(self, title, subtitle, header_color, body_color):
        card = QFrame()
        card.setMinimumHeight(100)
        card.setStyleSheet(
            f"QFrame {{ background-color: {body_color}; border-radius: 8px;"
            "border: 1px solid #ccc; }}"
        )
        layout = QVBoxLayout(card)
        layout.setSpacing(2)
        layout.setContentsMargins(0, 0, 0, 10)

        # Bandeau coloré en haut
        header = QLabel(title)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        header.setStyleSheet(
            f"background-color: {header_color}; color: white;"
            "border-top-left-radius: 7px; border-top-right-radius: 7px;"
            "padding: 6px; border: none;"
        )

        lbl_sub = QLabel(subtitle)
        lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_sub.setFont(QFont("Segoe UI", 8))
        lbl_sub.setStyleSheet(f"color: {header_color}; background: transparent; border: none;")

        lbl_val = QLabel("0 FCFA")
        lbl_val.setObjectName("val_label")
        lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_val.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        lbl_val.setStyleSheet(f"color: {header_color}; background: transparent; border: none;")

        layout.addWidget(header)
        layout.addWidget(lbl_sub)
        layout.addWidget(lbl_val)
        return card

    # ── Tableau ───────────────────────────────────────────────────────────────
    def setup_table(self):
        colonnes = ["N°", "Date", "Désignation", "Montant (FCFA)", "Payé par",
                    "Part R. (50%)", "Part A. (50%)", "Avance R.", "Avance A."]
        self.table.setColumnCount(len(colonnes))
        self.table.setHorizontalHeaderLabels(colonnes)

        # Style en-têtes colonnes
        self.table.horizontalHeader().setStyleSheet(
            f"QHeaderView::section {{"
            f"  background-color: {HEADER_BG}; color: white;"
            f"  font-family: 'Segoe UI'; font-size: 11px; font-weight: bold;"
            f"  padding: 6px; border: 1px solid #3d5166;"
            f"}}"
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        self.table.verticalHeader().hide()
        self.table.setAlternatingRowColors(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(True)
        self.table.setStyleSheet(
            "QTableWidget {"
            "  font-family: 'Segoe UI'; font-size: 12px;"
            "  gridline-color: #d0d7e0;"
            "  border: 1px solid #bbc8d8; border-radius: 6px;"
            "}"
            "QTableWidget::item { padding: 4px 8px; }"
            "QTableWidget::item:selected { background-color: #d0e8ff; color: #000; }"
        )

    def _make_centered_item(self, text):
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        return item

    # ── Chargement des données ─────────────────────────────────────────────────
    def charger_donnees(self):
        self.table.setRowCount(0)
        transactions = self.db.getAll()

        total_rivaldo = 0
        total_annie = 0

        for row_idx, trans in enumerate(transactions):
            self.table.insertRow(row_idx)
            id_trans, date, desc, montant, payeur = trans
            part = montant / 2

            # Fond de ligne alterné
            row_color = QColor(ROW_ODD) if row_idx % 2 == 0 else QColor(ROW_EVEN)

            def cell(text, align=Qt.AlignmentFlag.AlignCenter):
                item = QTableWidgetItem(text)
                item.setTextAlignment(align)
                item.setBackground(row_color)
                return item

            self.table.setItem(row_idx, 0, cell(str(id_trans)))
            self.table.setItem(row_idx, 1, cell(date))
            self.table.setItem(row_idx, 2, cell(desc, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter))
            self.table.setItem(row_idx, 3, cell(f"{montant:,.0f} FCFA"))

            # Badge coloré pour le payeur
            payeur_item = QTableWidgetItem(payeur)
            payeur_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if payeur == "Rivaldo":
                payeur_item.setBackground(QColor(BADGE_RIVALDO_BG))
                payeur_item.setForeground(QColor(BADGE_RIVALDO_FG))
                font = QFont("Segoe UI", 10, QFont.Weight.Bold)
                payeur_item.setFont(font)
            else:
                payeur_item.setBackground(QColor(BADGE_ANNIE_BG))
                payeur_item.setForeground(QColor(BADGE_ANNIE_FG))
                font = QFont("Segoe UI", 10, QFont.Weight.Bold)
                payeur_item.setFont(font)
            self.table.setItem(row_idx, 4, payeur_item)

            self.table.setItem(row_idx, 5, cell(f"{part:,.0f} FCFA"))
            self.table.setItem(row_idx, 6, cell(f"{part:,.0f} FCFA"))

            if payeur == "Rivaldo":
                total_rivaldo += montant
                avance_r = part
                avance_a = -part
            else:
                total_annie += montant
                avance_r = -part
                avance_a = part

            # Couleur verte si positif, rouge si négatif
            def avance_cell(val):
                item = QTableWidgetItem(f"{val:,.1f} FCFA")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setBackground(row_color)
                if val > 0:
                    item.setForeground(QColor("#1a6b2e"))
                elif val < 0:
                    item.setForeground(QColor("#c0392b"))
                return item

            self.table.setItem(row_idx, 7, avance_cell(avance_r))
            self.table.setItem(row_idx, 8, avance_cell(avance_a))

        # Mise à jour des cartes
        self.lbl_rivaldo_val.setText(f"{total_rivaldo:,.0f} FCFA")
        self.lbl_annie_val.setText(f"{total_annie:,.0f} FCFA")
        self.lbl_total_val.setText(f"{total_rivaldo + total_annie:,.0f} FCFA")

        # Bannière solde
        diff = total_rivaldo - total_annie
        if diff > 0:
            msg = f"Annie doit {diff:,.1f} FCFA à Rivaldo (il a avancé davantage)"
            self.lbl_solde.setText(msg)
            self.lbl_solde.setStyleSheet(
                f"background-color: {ALERT_BG}; color: {ALERT_FG};"
                "border-radius: 6px; padding: 8px;"
                "font-family: 'Segoe UI'; font-size: 11px; font-weight: bold;"
            )
            self.lbl_solde.show()
        elif diff < 0:
            msg = f"Rivaldo doit {abs(diff):,.1f} FCFA à Annie (elle a avancé davantage)"
            self.lbl_solde.setText(msg)
            self.lbl_solde.setStyleSheet(
                "background-color: #1e3a2a; color: #7ede9a;"
                "border-radius: 6px; padding: 8px;"
                "font-family: 'Segoe UI'; font-size: 11px; font-weight: bold;"
            )
            self.lbl_solde.show()
        else:
            self.lbl_solde.hide()

    # ── Actions ───────────────────────────────────────────────────────────────
    def ouvrir_formulaire(self):
        dialog = AddExpenseDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            self.db.ajouter_depenses(*data)
            self.charger_donnees()

    def modifier_selection(self):
        ligne = self.table.currentRow()
        if ligne < 0:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner une ligne à modifier.")
            return
        id_trans = self.table.item(ligne, 0).text()
        dialog = AddExpenseDialog(self)
        dialog.setWindowTitle("Modifier la dépense")
        montant_brut = self.table.item(ligne, 3).text().replace(",", "")
        dialog.set_data(
            self.table.item(ligne, 1).text(),
            self.table.item(ligne, 2).text(),
            montant_brut,
            self.table.item(ligne, 4).text()
        )
        if dialog.exec():
            data = dialog.get_data()
            self.db.modifier_depense(id_trans, *data)
            self.charger_donnees()

    def supprimer_selection(self):
        ligne = self.table.currentRow()
        if ligne < 0:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner une ligne à supprimer.")
            return
        id_trans = self.table.item(ligne, 0).text()
        designation = self.table.item(ligne, 2).text()
        reponse = QMessageBox.question(
            self, "Confirmation",
            f"Voulez-vous vraiment supprimer : {designation} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reponse == QMessageBox.StandardButton.Yes:
            self.db.supprimer_depense(id_trans)
            self.charger_donnees()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))

    login = LoginWindow()
    if login.exec():
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
    else:
        sys.exit()