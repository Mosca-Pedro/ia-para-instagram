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
            print(f"Erro na transcrição Whisper: {e}")
            return ""

    def gerar_estrategia_conteudo_dark(self, tema_video: str) -> str:
        system_prompt = (
            "Você é o copywriter-chefe da Pioneiro Invest, página dark de finanças, "
            "mentalidade de riqueza e renda digital no Instagram. Escreva de forma direta, "
            "incisiva e sem clichês motivacionais vazios. Foco total em retenção nos primeiros "
            "3 segundos e conversão para infoprodutos de entrada na Kiwify."
        )

        prompt = f"""
Analise a transcrição/tema do vídeo abaixo e crie o pacote de publicação para Reels da Pioneiro Invest:

Conteúdo do vídeo:
\"\"\"{tema_video}\"\"\"

Regras obrigatórias:
- Escolha APENAS UMA oferta principal conforme o tema do vídeo:
  * E-book "O Manual do Perfil Dark de Finanças" (R$ 19,90): ideal quando o vídeo fala de renda extra, começar do zero, criar página sem aparecer ou primeiro dinheiro na internet.
  * Treinamento Completo (R$ 97,90): ideal quando o vídeo fala de escala, algoritmo, monetização consistente, tráfego orgânico avançado ou mentalidade de execução.
- Não use emojis em excesso (máximo 2 discretos na legenda inteira).
- Não use frases batidas como "Você sabia que", "Arrasta pra cima" ou "Mude sua vida hoje".

Entregue exatamente nesta estrutura:

1. NOTA DE POTENCIAL VIRAL: [0 a 10] — [1 frase objetiva sobre retenção e compartilhamento].

2. GANCHOS DE TELA (máx. 8 palavras cada, em caixa alta para colocar no topo do vídeo):
- Opção A (Curiosidade/Segredo):
- Opção B (Alerta/Erro comum):
- Opção C (Contradição/Choque):

3. LEGENDA DE ALTA CONVERSÃO:
- Linha 1 (Gancho complementar que obriga a clicar em "mais").
- Corpo (3 a 4 frases curtas com quebra de linha, gerando identificação e autoridade).
- CTA Dupla (1 chamada para comentar uma palavra-chave ligada ao tema para engajar o algoritmo + 1 chamada direta para o link na bio da Pioneiro Invest destacando o benefício específico do produto escolhido e o valor acessível).

4. HASHTAGS (exatamente 8: 3 de nicho amplo, 3 de nicho específico de finanças/dark, 2 de intenção de compra/renda).
"""

        try:
            response = self.client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.65
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Erro ao processar IA: {e}"