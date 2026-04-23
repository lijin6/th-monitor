import smtplib
import os
from email.mime.text import MIMEText
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class EmailNotifier:
    def __init__(self, server, port):
        self.server = server
        self.port = port
        self.sender = os.getenv("SENDER_EMAIL")
        self.password = os.getenv("AUTH_CODE")
        self.receiver = os.getenv("RECEIVER_EMAIL")

    def send_alert(self, rate, route_name, advantage):
        if not all([self.sender, self.password, self.receiver]):
            print("System Error: Email configuration incomplete in .env")
            return

        subject = f"Exchange Rate Alert: {route_name}"
        body = (
            f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Best Route: {route_name}\n"
            f"Effective Rate: {rate:.4f}\n"
            f"Advantage vs Bank: {advantage:.2f}%\n"
            f"Action: Consider converting CNY to USDT now."
        )
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = self.sender
        msg['To'] = self.receiver

        try:
            with smtplib.SMTP_SSL(self.server, self.port) as s:
                s.login(self.sender, self.password)
                s.sendmail(self.sender, self.receiver, msg.as_string())
            print("Notification sent successfully.")
        except Exception as e:
            print(f"Failed to send notification: {e}")