from src.video_editor import VideoEditor
from src.ai_analyzer import AIAnalyzer
from src.email_notifier import EmailNotifier

def executar_ciclo_pioneiro():
    print("🚀 [Pioneiro Invest] Iniciando o agente autônomo...")

    # Passo 1: Edição automática do vídeo bruto para o formato Reels (9:16)
    editor = VideoEditor()
    video_entrada = "inputs/bruto_exemplo.mp4"
    video_saida = "outputs/reels_pronto.mp4"
    
    print("🎬 Editando e convertendo o vídeo para Reels dark...")
    sucesso_edicao = editor.preparar_reels_dark(video_entrada, video_saida)
    
    if not sucesso_edicao:
        print("❌ Falha na edição do vídeo. Certifique-se de que o arquivo 'inputs/bruto_exemplo.mp4' existe.")
        return

    # Passo 2: A IA analisa o tema e gera a estratégia, gancho, legenda e avaliação
    analyzer = AIAnalyzer()
    dados_exemplo = (
        "Tema do vídeo bruto: Como estruturar funis de infoprodutos de baixo ticket (e-book de R$ 19,90 "
        "e treinamento de R$ 97,90) focando em tráfego orgânico com páginas dark."
    )
    
    print("🤖 Gerando estratégia de viralização com IA...")
    estrategia_gerada = analyzer.gerar_estrategia_conteudo_dark(dados_exemplo)

    # Passo 3: Envia tudo para o seu e-mail pessoal para revisão e aprovação manual
    notifier = EmailNotifier()
    print("📧 Enviando relatório e notas estratégicas para o seu e-mail...")
    notifier.enviar_alerta_estrategia(estrategia_gerada)

    print("✅ Ciclo concluído com sucesso! Verifique sua caixa de entrada e a pasta outputs/.")

if __name__ == "__main__":
    executar_ciclo_pioneiro()