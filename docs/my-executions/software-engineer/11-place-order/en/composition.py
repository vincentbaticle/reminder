import sqlite3

from place_order import PlaceOrder, SqliteOrderStore
from smtp_notifier import SmtpNotifier

# Good: the real adapters are wired once, at startup
place_order = PlaceOrder(SqliteOrderStore(sqlite3.connect("shop.db")), SmtpNotifier("smtp.example.com"))
