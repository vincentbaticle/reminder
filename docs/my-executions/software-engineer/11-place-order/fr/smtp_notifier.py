import smtplib


# Bien : l'adaptateur SMTP reçoit son hôte par le constructeur, comme SqliteOrderStore reçoit sa connexion
class SmtpNotifier:
    def __init__(self, host: str) -> None:
        self._host = host

    # Bien : la connexion au serveur n'est ouverte qu'au moment d'envoyer
    def order_confirmed(self, email: str, total: float) -> None:
        with smtplib.SMTP(self._host) as server:
            server.sendmail("shop@example.com", email, f"Total : {total} EUR")
