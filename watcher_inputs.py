import os
import re
import shutil
import time
import uuid

from src.ai_analyzer import AIAnalyzer
from src.email_notifier import EmailNotifier
from src.storage import StorageManager
from src.video_editor import VideoEditor

PASTA_INPUTS = "inputs"
PASTA_OUTPUTS = "outputs"
PASTA_PROCESSADOS = os.path.join(PASTA_INPUTS, "processados")
EXTENSOES_VALIDAS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
PADRAO_TEMP_UPLOAD = re.compile(r"^bruto_[0-9a-f]{8}\.", re.IGNORECASE)

os.makedirs(PASTA_INPUTS, exist_ok=True)
os.makedirs(PASTA_OUTPUTS, exist_ok=True)
os.makedirs(PASTA_PROCESSADOS, exist_ok=True)

editor = VideoEditor()
analyzer = AIAnalyzer()
notifier = EmailNotifier()
storage = StorageManager()


def _arquivo_estavel(caminho: str, espera: float = 1.5) -> bool:
    try:
        t1 = os.path.getsize(caminho)
        time.sleep(espera)
        t2 = os.path.getsize(caminho)
        if t1 <= 0 or t1 != t2:
            return False
        with open(caminho, "rb"):
            return True
    except OSError:
        return False


def processar_arquivo_entrada(caminho_entrada: str) -> None:
    nome_base = os.path.basename(caminho_entrada)
    if PADRAO_TEMP_UPLOAD.match(nome_base):
        return

    extensao = os.path.splitext(nome_base)[1].lower()
    if extensao not in EXTENSOES_VALIDAS:
        return

    if not _arquivo_estavel(caminho_entrada):
        return

    uid = uuid.uuid4().hex[:8]
    caminho_saida = os.path.join(PASTA_OUTPUTS, f"reels_{uid}.mp4").replace(os.sep, "/")
    caminho_audio = os.path.join(PASTA_OUTPUTS, f"audio_{uid}.mp3").replace(os.sep, "/")

    sucesso = editor.preparar_reels_dark(caminho_entrada, caminho_saida)
    if not sucesso:
        print(f"Falha ao converter para 9:16: {nome_base}")
        return

    transcricao = ""
    if editor.extrair_audio(caminho_entrada, caminho_audio):
        transcricao = analyzer.transcrever_audio(caminho_audio)
        if os.path.exists(caminho_audio):
            try:
                os.remove(caminho_audio)
            except OSError:
                pass

    contexto = (
        "Marca: Pioneiro Invest | Foco: tráfego orgânico com páginas dark e funil de "
        "infoprodutos de baixo ticket na Kiwify (e-book R$ 19,90 e treinamento R$ 97,90)."
    )
    if transcricao:
        contexto += f'\nTranscrição real da fala no vídeo: "{transcricao}"'

    estrategia = analyzer.gerar_estrategia_conteudo_dark(contexto)
    registro = storage.registrar_video(
        nome_original=nome_base,
        caminho_video_pronto=caminho_saida,
        transcricao=transcricao,
        estrategia=estrategia,
    )
    notifier.enviar_alerta_estrategia(estrategia, video_id=registro["id"])

    destino_processado = os.path.join(PASTA_PROCESSADOS, f"{uid}_{nome_base}")
    try:
        shutil.move(caminho_entrada, destino_processado)
    except OSError:
        pass

    print(f"Processado automaticamente: {nome_base} -> {caminho_saida} (id={registro['id']})")


def iniciar_monitor(intervalo_segundos: float = 3.0) -> None:
    print(f"Monitorando '{PASTA_INPUTS}/' para novos vídeos...")
    while True:
        try:
            for nome in os.listdir(PASTA_INPUTS):
                caminho = os.path.join(PASTA_INPUTS, nome)
                if os.path.isfile(caminho):
                    processar_arquivo_entrada(caminho)
        except Exception as e:
            print(f"Erro no loop do monitor: {e}")
        time.sleep(intervalo_segundos)


if __name__ == "__main__":
    iniciar_monitor()