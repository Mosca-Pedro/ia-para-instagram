import os
from src.video_editor import VideoEditor
from src.ai_analyzer import AIAnalyzer
from src.email_notifier import EmailNotifier


def executar_ciclo_pioneiro():
    print("🚀 [Pioneiro Invest] Iniciando o agente autônomo...")

    editor = VideoEditor()
    analyzer = AIAnalyzer()
    notifier = EmailNotifier()

    video_entrada = "inputs/bruto_exemplo.mp4"
    video_saida = "outputs/reels_pronto.mp4"
    audio_temp = "outputs/audio_temp.mp3"

    # Passo 1: Edição automática do vídeo bruto para o formato Reels (9:16)
    print("🎬 Editando e convertendo o vídeo para Reels dark...")
    sucesso_edicao = editor.preparar_reels_dark(video_entrada, video_saida)

    if not sucesso_edicao:
        print("❌ Falha na edição do vídeo. Certifique-se de que o arquivo 'inputs/bruto_exemplo.mp4' existe.")
        return

    # Passo 2: Extração de áudio e transcrição real via Whisper (Groq)
    contexto_conteudo = (
        "Tema base: Como estruturar funis de infoprodutos de baixo ticket (e-book de R$ 19,90 "
        "e treinamento de R$ 97,90) focando em tráfego orgânico com páginas dark."
    )

    if editor.extrair_audio(video_entrada, audio_temp):
        print("📝 Transcrevendo áudio com whisper-large-v3-turbo...")
        transcricao = analyzer.transcrever_audio(audio_temp)

        if transcricao:
            print("✅ Transcrição obtida com sucesso!")
            contexto_conteudo = (
                f"{contexto_conteudo}\n"
                f"Transcrição real da fala no vídeo: \"{transcricao}\""
            )
        else:
            print("⚠️ Não foi possível obter fala transcrita; usando contexto base.")

        # Remove o arquivo de áudio temporário após o uso
        if os.path.exists(audio_temp):
            try:
                os.remove(audio_temp)
            except OSError:
                pass

    # Passo 3: A IA analisa o conteúdo/transcrição e gera a estratégia completa
    print("🤖 Gerando estratégia de viralização com IA...")
    estrategia_gerada = analyzer.gerar_estrategia_conteudo_dark(contexto_conteudo)

    # Passo 4: Envia tudo para o seu e-mail pessoal para revisão e aprovação manual
    print("📧 Enviando relatório e notas estratégicas para o seu e-mail...")
    notifier.enviar_alerta_estrategia(estrategia_gerada)

    print("✅ Ciclo concluído com sucesso! Verifique sua caixa de entrada e a pasta outputs/.")


if __name__ == "__main__":
    executar_ciclo_pioneiro()