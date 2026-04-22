import sqlite3

class DatabaseManager:
  def __init__(self, db_name='elevage.db'):
   self.conn = sqlite3.connect(db_name)
   self.cursor = self.conn.cursor()
   self.create_table()
  
  def create_table(self):
   query = """CREATE TABLE IF NOT EXISTS Transactions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    description TEXT,
    montant REAL,
    payeur TEXT
   )"""
   self.cursor.execute(query)
   self.conn.commit()
   
  def ajouter_depenses(self, date, description, montant, payeur):
   query = "INSERT INTO Transactions (date, description, montant, payeur) VALUES (?,?,?,?)"
   self.cursor.execute(query, (date, description, montant, payeur))
   self.conn.commit()
  
  def supprimer_depense(self, id_trans):
        query = "DELETE FROM transactions WHERE id = ?"
        self.cursor.execute(query, (id_trans,))
        self.conn.commit()

  def modifier_depense(self, id_trans, date, description, montant, payeur):
        query = """
        UPDATE transactions 
        SET date = ?, description = ?, montant = ?, payeur = ? 
        WHERE id = ?
        """
        self.cursor.execute(query, (date, description, montant, payeur, id_trans))
        self.conn.commit()
  
  def getAll(self):
   query = "SELECT * FROM Transactions"
   self.cursor.execute(query)
   return self.cursor.fetchall()

  