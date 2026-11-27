import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from src.config import settings


class EmailNotifier:
    def enviar_alerta_estrategia(self, conteudo_estrategia: str, video_id: str = "") -> bool:
        url_base = os.getenv("PAINEL_URL", "http://127.0.0.1:8000")
        link_revisao = f"{url_base}/?id={video_id}" if video_id else url_base

        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🎬 [Pioneiro Invest] Novo Reels pronto para revisão ({video_id or 'Lote'})"
        msg["From"] = settings.EMAIL_REMETENTE
        msg["To"] = settings.EMAIL_DESTINATARIO

        texto_simples = (
            f"Novo Reels processado e aguardando sua aprovação!\n\n"
            f"👉 Revisar, aprovar ou descartar no painel:\n{link_revisao}\n\n"
            f"--- ESTRATÉGIA GERADA ---\n{conteudo_estrategia}"
        )

        html_estrategia = conteudo_estrategia.replace("\n", "<br>")
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; background-color: #0b0f19; color: #e2e8f0; padding: 24px;">
            <div style="max-width: 640px; margin: auto; background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 24px;">
              <h2 style="color: #10b981; margin-top: 0;">Pioneiro Invest — Revisão de Reels</h2>
              <p style="color: #9ca3af;">O vídeo foi convertido para 9:16, transcrito e analisado pela IA.</p>
              <div style="margin: 24px 0;">
                <a href="{link_revisao}"
                   style="background-color: #10b981; color: #052e16; padding: 12px 22px; text-decoration: none; font-weight: bold; border-radius: 8px; display: inline-block;">
                   Abrir Painel para Revisar e Aprovar
                </a>
              </div>
              <p style="font-size: 12px; color: #6b7280;">Link direto: {link_revisao}</p>
              <hr style="border: 0; border-top: 1px solid #1f2937; margin: 20px 0;">
              <div style="font-size: 14px; line-height: 1.6; color: #d1d5db;">
                {html_estrategia}
              </div>
            </div>
          </body>
        </html>
        """

        msg.attach(MIMEText(texto_simples, "plain", "utf-8"))
        msg.attach(MIMEText(html, "html", "utf-8"))

        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(settings.EMAIL_REMETENTE, settings.SENHA_APP_EMAIL)
                server.send_message(msg)
            print("📧 Alerta estratégico com link do painel enviado com sucesso!")
            return True
        except Exception as e:
            print(f"❌ Erro ao enviar e-mail: {e}")
            return False