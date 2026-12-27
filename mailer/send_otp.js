/**
 * LogiTrack Pro - Nodemailer OTP Sender
 *
 * Reads a JSON payload from stdin:
 * {
 *   "to": "user@example.com",
 *   "otp": "123456",
 *   "fullName": "User Name",
 *   "expireMinutes": 10,
 *   "smtp": {
 *     "host": "smtp.gmail.com",
 *     "port": 587,
 *     "user": "your_email@gmail.com",
 *     "password": "your_app_password",
 *     "fromName": "LogiTrack Pro",
 *     "useTls": true
 *   }
 * }
 *
 * Outputs a single JSON object to stdout:
 * { "ok": true, "message": "..." } or { "ok": false, "message": "..." }
 */

const nodemailer = require("nodemailer");

function respond(ok, message, exitCode = 0) {
  process.stdout.write(JSON.stringify({ ok, message }));
  process.exit(exitCode);
}

function readStdin() {
  return new Promise((resolve, reject) => {
    let data = "";
    process.stdin.setEncoding("utf8");
    process.stdin.on("data", (chunk) => {
      data += chunk;
    });
    process.stdin.on("end", () => resolve(data));
    process.stdin.on("error", reject);
  });
}

function escapeHtml(text) {
  return String(text || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

async function main() {
  let payload;
  try {
    const raw = await readStdin();
    payload = JSON.parse(raw);
  } catch (err) {
    respond(false, `Invalid JSON input: ${err.message}`, 1);
  }

  const to = String(payload.to || "").trim();
  const otp = String(payload.otp || "").trim();
  const fullName = String(payload.fullName || "User").trim();
  const expireMinutes = Number(payload.expireMinutes || 10);
  const smtp = payload.smtp || {};

  if (!to || !otp) {
    respond(false, "Missing recipient email or OTP code.", 1);
  }

  if (!smtp.host || !smtp.port || !smtp.user || !smtp.password) {
    respond(
      false,
      "SMTP email settings are not configured. Set SMTP_HOST, SMTP_PORT, SMTP_USER, and SMTP_PASSWORD in .env.",
      1
    );
  }

  const port = Number(smtp.port);
  const secure = port === 465 || smtp.useTls === false ? port === 465 : false;
  const fromName = smtp.fromName || "LogiTrack Pro";

  const transporter = nodemailer.createTransport({
    host: smtp.host,
    port,
    secure,
    auth: {
      user: smtp.user,
      pass: smtp.password,
    },
    tls: {
      rejectUnauthorized: true,
    },
  });

  const safeName = escapeHtml(fullName);
  const safeOtp = escapeHtml(otp);

  const plainBody = [
    `Hello ${fullName},`,
    "",
    `Your LogiTrack Pro password reset OTP is: ${otp}`,
    "",
    `This code is valid for ${expireMinutes} minutes.`,
    "If you did not request a password reset, you can safely ignore this email.",
    "",
    "Regards,",
    "LogiTrack Pro Team",
  ].join("\n");

  const htmlBody = `<!DOCTYPE html>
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
                Hello <strong style="color:#17243A;">${safeName}</strong>,<br>
                Use the One-Time Password (OTP) below to reset your LogiTrack Pro account password:
              </p>
              <div style="background:#F3F6FB;border:1px dashed #1456B8;border-radius:10px;
                          padding:18px;text-align:center;margin:0 0 20px;">
                <span style="font-size:32px;font-weight:700;letter-spacing:8px;color:#1456B8;">
                  ${safeOtp}
                </span>
              </div>
              <p style="margin:0 0 10px;color:#6C7A90;font-size:13px;line-height:1.5;">
                This OTP is valid for <strong style="color:#17243A;">${expireMinutes} minutes</strong>.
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
</html>`;

  try {
    await transporter.sendMail({
      from: `"${fromName}" <${smtp.user}>`,
      to,
      subject: "LogiTrack Pro - Password Reset OTP",
      text: plainBody,
      html: htmlBody,
    });
    respond(true, `OTP sent successfully to ${to}.`, 0);
  } catch (err) {
    if (err && err.code === "EAUTH") {
      respond(
        false,
        "SMTP authentication failed. Check SMTP_USER and SMTP_PASSWORD (for Gmail, use an App Password).",
        1
      );
    }
    respond(false, `Nodemailer failed to send email: ${err.message || err}`, 1);
  }
}

main().catch((err) => {
  respond(false, `Unexpected error: ${err.message || err}`, 1);
});
