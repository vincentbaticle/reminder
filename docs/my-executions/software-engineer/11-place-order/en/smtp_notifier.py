import smtplib


# Good: the SMTP adapter receives its host through the constructor, as SqliteOrderStore receives its connection
class SmtpNotifier:
    def __init__(self, host: str) -> None:
        self._host = host

    # Good: the connection to the server is only opened when sending
    def order_confirmed(self, email: str, total: float) -> None:
        with smtplib.SMTP(self._host) as server:
            server.sendmail("shop@example.com", email, f"Total: {total} EUR")
