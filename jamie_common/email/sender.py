"""
統一 Email 發送引擎
==================
支援 Gmail SMTP（App Password）和 Gmail OAuth2
所有專案共用此模組發送 Email
"""

import smtplib
import os
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from pathlib import Path


def _get_smtp_connection():
    """建立 Gmail SMTP 連線"""
    password = os.environ.get("GMAIL_APP_PASSWORD")
    if not password:
        raise ValueError("GMAIL_APP_PASSWORD 環境變數未設定")

    sender = os.environ.get("GMAIL_SENDER", "backup901012@gmail.com")
    server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
    server.login(sender, password)
    return server, sender


def send_email(
    to_emails: list,
    subject: str,
    html_body: str = None,
    plain_body: str = None,
    sender_name: str = None,
):
    """
    發送純文字或 HTML Email

    參數:
        to_emails: 收件人 Email 列表
        subject: 郵件主題
        html_body: HTML 正文（可選）
        plain_body: 純文字正文（可選）
        sender_name: 寄件人顯示名稱
    """
    server, sender = _get_smtp_connection()

    try:
        for recipient in to_emails:
            msg = MIMEMultipart("alternative")
            msg["From"] = f"{sender_name} <{sender}>" if sender_name else sender
            msg["To"] = recipient
            msg["Subject"] = subject

            if plain_body:
                msg.attach(MIMEText(plain_body, "plain", "utf-8"))
            if html_body:
                msg.attach(MIMEText(html_body, "html", "utf-8"))

            server.sendmail(sender, [recipient], msg.as_string())
            print(f"  ✓ 已發送: {recipient}")
    finally:
        server.quit()

    print(f"✅ Email 發送完成（{len(to_emails)} 封）")


def send_email_with_pdf(
    to_emails: list,
    subject: str,
    html_body: str = None,
    plain_body: str = None,
    pdf_path: str = None,
    sender_name: str = None,
):
    """
    發送帶 PDF 附件的 Email

    參數:
        to_emails: 收件人 Email 列表
        subject: 郵件主題
        html_body: HTML 正文
        plain_body: 純文字正文
        pdf_path: PDF 附件路徑
        sender_name: 寄件人顯示名稱
    """
    server, sender = _get_smtp_connection()

    try:
        for recipient in to_emails:
            msg = MIMEMultipart("mixed")
            msg["From"] = f"{sender_name} <{sender}>" if sender_name else sender
            msg["To"] = recipient
            msg["Subject"] = subject

            # 正文
            alt = MIMEMultipart("alternative")
            if plain_body:
                alt.attach(MIMEText(plain_body, "plain", "utf-8"))
            if html_body:
                alt.attach(MIMEText(html_body, "html", "utf-8"))
            msg.attach(alt)

            # PDF 附件
            if pdf_path and os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    att = MIMEBase("application", "pdf")
                    att.set_payload(f.read())
                    encoders.encode_base64(att)
                    filename = Path(pdf_path).name
                    att.add_header("Content-Disposition", "attachment", filename=filename)
                    msg.attach(att)

            server.sendmail(sender, [recipient], msg.as_string())
            print(f"  ✓ 已發送（含附件）: {recipient}")
    finally:
        server.quit()

    print(f"✅ Email 發送完成（{len(to_emails)} 封，含 PDF 附件）")


def load_recipients(group: str = "default", recipients_path: str = None) -> list:
    """
    從 recipients.json 讀取收件人列表

    參數:
        group: 群組名稱
        recipients_path: recipients.json 路徑
    返回:
        Email 地址列表
    """
    if not recipients_path:
        # 嘗試當前目錄
        recipients_path = "recipients.json"

    if not os.path.exists(recipients_path):
        print(f"⚠️ {recipients_path} 不存在，使用預設收件人")
        return [os.environ.get("DEFAULT_RECIPIENT", "cbe566@gmail.com")]

    with open(recipients_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    groups = data.get("groups", {})
    group_data = groups.get(group, groups.get("default", {}))
    to_list = group_data.get("to", [])

    return [r["email"] if isinstance(r, dict) else r for r in to_list]
