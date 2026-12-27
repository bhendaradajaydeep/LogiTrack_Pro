import base64
import html
import smtplib
import ssl
from email.message import EmailMessage

from config import OTP_EXPIRE_MINUTES, SMTP_CONFIG


def _smtp_login(server: smtplib.SMTP, sender_email: str, sender_password: str) -> None:
    """Authenticate cleanly using AUTH PLAIN first, falling back to standard login.

    Some networks/servers drop connections mid-handshake on AUTH LOGIN while AUTH PLAIN
    returns the clear SMTP status code (e.g. 235 OK or 535 BadCredentials).
    """
    auth_features = (server.esmtp_features.get("auth") or "").upper()
    if "PLAIN" in auth_features:
        token = base64.b64encode(
            f"\0{sender_email}\0{sender_password}".encode("utf-8")
        ).decode("ascii")
        code, resp = server.docmd("AUTH", f"PLAIN {token}")
        if code == 235:
            return
        if code == 535:
            raise smtplib.SMTPAuthenticationError(code, resp)
        raise smtplib.SMTPResponseException(code, resp)
    server.login(sender_email, sender_password)


def is_smtp_configured() -> bool:
    """Return True when required Gmail SMTP credentials are configured."""
    return bool(
        SMTP_CONFIG.get("host")
        and SMTP_CONFIG.get("port")
        and SMTP_CONFIG.get("email")
        and SMTP_CONFIG.get("password")
    )


def send_otp_email(to_email: str, otp_code: str, full_name: str = "User") -> tuple[bool, str]:
    """Send a 6-digit password reset OTP email using Python smtplib (SSL) and EmailMessage.

    Returns (success, message).
    """
    if not is_smtp_configured():
        return (
            False,
            "Gmail SMTP is not configured.\n"
            "Create a .env file from .env.example and set SMTP_EMAIL and SMTP_PASSWORD.",
        )

    host = str(SMTP_CONFIG["host"])
    port = int(SMTP_CONFIG["port"])
    sender_email = str(SMTP_CONFIG["email"]).strip()
    sender_password = str(SMTP_CONFIG["password"])
    from_name = str(SMTP_CONFIG.get("from_name") or "LogiTrack Pro").strip()

    safe_name = html.escape(full_name or "User")
    safe_otp = html.escape(str(otp_code))

    msg = EmailMessage()
    msg["Subject"] = "LogiTrack Pro - Password Reset OTP"
    msg["From"] = f"{from_name} <{sender_email}>"
    msg["To"] = to_email

    plain_body = (
        f"Hello {full_name},\n\n"
        f"Your LogiTrack Pro password reset OTP is: {otp_code}\n\n"
        f"This OTP is valid for {OTP_EXPIRE_MINUTES} minutes.\n"
        "Do not share this code with anyone.\n\n"
        "If you did not request a password reset, you can safely ignore this email.\n\n"
        "Regards,\n"
        "LogiTrack Pro Team"
    )
    msg.set_content(plain_body)

    html_body = f"""\
<!DOCTYPE html>
<html>
<body style="margin:0;padding:0;background-color:#F3F6FB;font-family:'Segoe UI',Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="padding:32px 16px;">
    <tr>
      <td align="center">
        <table width="480" cellpadding="0" cellspacing="0"
               style="background:#FFFFFF;border-radius:12px;border:1px solid #DFE6F0;overflow:hidden;">
          <tr>
            <td style="background:#102746;padding:24px 32px;text-align:center;">
              <h1 style="margin:0;color:#FFFFFF;font-size:22px;font-weight:700;">LogiTrack Pro</h1>
              <p style="margin:6px 0 0;color:#C5D5EA;font-size:13px;">Smart Logistics. Better Tomorrow.</p>
            </td>
          </tr>
          <tr>
            <td style="padding:32px;">
              <h2 style="margin:0 0 12px;color:#17243A;font-size:18px;">Password Reset Request</h2>
              <p style="margin:0 0 20px;color:#6C7A90;font-size:14px;line-height:1.5;">
                Hello <strong style="color:#17243A;">{safe_name}</strong>,<br>
                Use the One-Time Password (OTP) below to reset your LogiTrack Pro account password:
              </p>
              <div style="background:#F3F6FB;border:1px dashed #1456B8;border-radius:10px;
                          padding:18px;text-align:center;margin:0 0 20px;">
                <span style="font-size:32px;font-weight:700;letter-spacing:8px;color:#1456B8;">
                  {safe_otp}
                </span>
              </div>
              <p style="margin:0 0 10px;color:#6C7A90;font-size:13px;line-height:1.5;">
                This OTP is valid for <strong style="color:#17243A;">{OTP_EXPIRE_MINUTES} minutes</strong>.
                Do not share this code with anyone.
              </p>
              <p style="margin:0;color:#6C7A90;font-size:12px;">
                If you did not request this reset, you can safely ignore this email.
              </p>
            </td>
          </tr>
          <tr>
            <td style="background:#F8FAFD;padding:14px 32px;text-align:center;border-top:1px solid #DFE6F0;">
              <p style="margin:0;color:#6C7A90;font-size:12px;">&copy; LogiTrack Pro</p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""
    msg.add_alternative(html_body, subtype="html")

    context = ssl.create_default_context()

    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=15, context=context) as server:
                server.ehlo()
                _smtp_login(server, sender_email, sender_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=15) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                _smtp_login(server, sender_email, sender_password)
                server.send_message(msg)
        return True, "OTP email sent successfully."
    except smtplib.SMTPAuthenticationError:
        return (
            False,
            "Gmail SMTP authentication failed. Verify SMTP_EMAIL and SMTP_PASSWORD "
            "(use a 16-character Google App Password, not your regular password).",
        )
    except (smtplib.SMTPException, OSError) as exc:
        return False, f"Failed to send OTP email: {exc}"
    except Exception as exc:
        return False, f"Unexpected email error: {exc}"
