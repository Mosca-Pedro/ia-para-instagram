import smtplib
from email.message import EmailMessage
from src.config import settings

class EmailNotifier:
    def enviar_alerta_estrategia(self, conteudo_gerado):
        """Envia o relatório completo com a nota de viralização e estratégia direto para o e-mail do Pedro."""
        msg = EmailMessage()
        msg.set_content(
            f"🤖 Olá Pedro,\n\n"
            f"O agente autônomo da Pioneiro Invest concluiu a análise e estruturou o próximo conteúdo viral.\n\n"
            f"{conteudo_gerado}\n\n"
            f"---\n"
            f"⚠️ Controle de Qualidade: Revise o gancho, a legenda e a nota estratégica antes de publicar nas redes."
        )
        
        msg['Subject'] = "🚨 [Pioneiro Invest] Nova Estratégia + Nota de Viralização Pronta"
        msg['From'] = settings.EMAIL_REMETENTE
        msg['To'] = settings.EMAIL_DESTINATARIO

        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(settings.EMAIL_REMETENTE, settings.SENHA_APP_EMAIL)
                smtp.send_message(msg)
            print("📧 Alerta estratégico enviado com sucesso para o seu e-mail!")
        except Exception as e:
            print(f"❌ Erro ao enviar e-mail: {e}")