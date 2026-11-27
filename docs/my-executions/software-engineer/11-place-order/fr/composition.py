import sqlite3

from place_order import PlaceOrder, SqliteOrderStore
from smtp_notifier import SmtpNotifier

# Bien : les adaptateurs réels sont assemblés une seule fois, au démarrage
place_order = PlaceOrder(SqliteOrderStore(sqlite3.connect("shop.db")), SmtpNotifier("smtp.example.com"))
