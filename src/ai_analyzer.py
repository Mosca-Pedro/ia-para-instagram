import os
from openai import OpenAI
from src.config import settings


class AIAnalyzer:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

    def transcrever_audio(self, caminho_audio: str) -> str:
        """Transcreve o áudio usando whisper-large-v3-turbo via endpoint Groq."""
        try:
            with open(caminho_audio, "rb") as arquivo_audio:
                transcricao = self.client.audio.transcriptions.create(
                    file=(os.path.basename(caminho_audio), arquivo_audio),
                    model="whisper-large-v3-turbo",
                    language="pt",
                    response_format="text",
                )
            if isinstance(transcricao, str):
                return transcricao.strip()
            return getattr(transcricao, "text", "").strip()
        except Exception as e:
            print(f"⚠️ Erro na transcrição Whisper: {e}")
            return ""

    def gerar_estrategia_conteudo_dark(self, tema_video: str) -> str:
        prompt = f"""
        Você é um especialista em copywriting e crescimento de páginas dark de finanças e mentalidade no Instagram (Pioneiro Invest).
        Analise o tema do vídeo abaixo e gere um pacote estratégico completo para postagem:

        Tema do vídeo: {tema_video}

        Entregue exatamente nesta estrutura:
1. Nota de Potencial Viral (0 a 10) e justificativa curta.
2. Gancho de 3 segundos (texto para tela/narração inicial).
3. Legenda persuasiva com quebras de linha e CTA final para o link da bio (e-book R$ 19,90 / treinamento R$ 97,90).
4. 10 Hashtags estratégicas.
        """

        try:
            response = self.client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": "Você é um estrategista digital focado em retenção e conversão no Instagram."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ Erro ao processar IA: {e}"