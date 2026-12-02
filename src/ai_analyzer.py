import os
import re
from typing import Optional
from openai import OpenAI
from src.config import settings


class AIAnalyzer:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url="https://api.groq.com/openai/v1",
        )

    def transcrever_audio(self, caminho_audio: str) -> str:
        if not caminho_audio or not os.path.isfile(caminho_audio):
            return ""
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
            return (getattr(transcricao, "text", "") or "").strip()
        except Exception as e:
            print(f"Erro na transcrição Whisper: {e}")
            return ""

    def extrair_gancho_principal(self, estrategia: str) -> str:
        if not estrategia:
            return ""
        for linha in estrategia.splitlines():
            limpa = linha.strip()
            if limpa.startswith("- Opção A"):
                parte = limpa.split(":", 1)[1] if ":" in limpa else limpa
                parte = re.sub(r"\*+", "", parte).strip()
                return parte[:70]
        return ""

    def gerar_estrategia_conteudo_dark(self, tema_video: str) -> str:
        system_prompt = (
            "Você é o copywriter-chefe da Pioneiro Invest, página dark de finanças, "
            "mentalidade de riqueza e renda digital no Instagram. Escreva de forma direta, "
            "incisiva e sem clichês motivacionais vazios. Foco total em retenção nos primeiros "
            "3 segundos, clareza de proposta de valor e conversão natural para infoprodutos na Kiwify."
        )

        prompt = f"""
Analise a transcrição/tema do vídeo abaixo e crie o pacote de publicação para Reels da Pioneiro Invest:

Conteúdo do vídeo:
\"\"\"{tema_video}\"\"\"

Regras obrigatórias de funil e oferta:
- Escolha APENAS UMA oferta principal conforme o nível e a dor do vídeo:
  - E-book "O Manual do Perfil Dark de Finanças" (R$ 19,90): escolha quando o vídeo tratar de começar do zero, criar página sem aparecer, montar estrutura dark ou fazer os primeiros reais na internet.
  - Treinamento Completo (R$ 97,90): escolha quando o vídeo tratar de escala, consistência, retenção/algoritmo, tráfego orgânico avançado ou disciplina de execução.
- Não cite o preço ou benefício da outra oferta para não dividir o foco do clique.
- Use no máximo 2 emojis discretos na legenda inteira (ou 0).
- Não use frases batidas como "Você sabia que", "Arrasta pra cima", "Mude sua vida hoje" ou "Transforme sua realidade".
- Frases curtas, ritmo rápido e linguagem natural de quem opera páginas dark.

Entregue exatamente nesta estrutura:

1. NOTA DE POTENCIAL VIRAL: [0 a 10] — [1 frase objetiva sobre retenção e compartilhamento].

2. GANCHOS DE TELA (máx. 8 palavras cada, em caixa alta para colocar no topo do vídeo):
- Opção A (Curiosidade/Segredo):
- Opção B (Alerta/Erro comum):
- Opção C (Contradição/Choque):

3. LEGENDA DE ALTA CONVERSÃO:
- Linha 1 (Gancho complementar direto que puxa o clique em "mais").
- Corpo (3 a 4 frases curtas com quebra de linha, gerando identificação e autoridade).
- CTA Dupla (1 chamada para comentar uma palavra-chave ligada ao tema para engajar o algoritmo + 1 chamada direta para o link na bio da Pioneiro Invest destacando o produto escolhido e o valor de R$ 19,90 ou R$ 97,90).

4. HASHTAGS (exatamente 8: 3 de nicho amplo, 3 de nicho específico de finanças/dark, 2 de intenção de compra/renda).
"""

        try:
            response = self.client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.65,
            )
            conteudo = (response.choices[0].message.content or "").strip()
            return conteudo or "Erro ao processar IA: resposta vazia do modelo."
        except Exception as e:
            return f"Erro ao processar IA: {e}"