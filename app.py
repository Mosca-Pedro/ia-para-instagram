import os
import shutil
import uuid
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.ai_analyzer import AIAnalyzer
from src.email_notifier import EmailNotifier
from src.storage import StorageManager
from src.video_editor import VideoEditor

os.makedirs("inputs", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app = FastAPI(title="Pioneiro Invest — Agente Autônomo de Reels")
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")
templates = Jinja2Templates(directory="templates")

editor = VideoEditor()
analyzer = AIAnalyzer()
notifier = EmailNotifier()
storage = StorageManager()


@app.get("/", response_class=HTMLResponse)
def exibir_painel(request: Request, id: Optional[str] = None, msg: Optional[str] = None):
    videos = storage.listar_todos()
    video_destaque = storage.buscar_por_id(id) if id else (videos[0] if videos else None)
    return templates.TemplateResponse(
        request=request,
        name="painel.html",
        context={
            "videos": videos,
            "destaque": video_destaque,
            "msg": msg,
        },
    )


@app.post("/api/videos/upload")
async def enviar_video(
    arquivo: UploadFile = File(...),
    tema_extra: str = Form(""),
):
    uid = uuid.uuid4().hex[:8]
    extensao = os.path.splitext(arquivo.filename or "video.mp4")[1] or ".mp4"
    caminho_entrada = f"inputs/bruto_{uid}{extensao}"
    caminho_saida = f"outputs/reels_{uid}.mp4"
    caminho_audio = f"outputs/audio_{uid}.mp3"

    with open(caminho_entrada, "wb") as buffer:
        shutil.copyfileobj(arquivo.file, buffer)

    sucesso = editor.preparar_reels_dark(caminho_entrada, caminho_saida)
    if not sucesso:
        raise HTTPException(status_code=500, detail="Falha ao converter o vídeo para 9:16.")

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
    if tema_extra.strip():
        contexto += f"\nDirecionamento adicional: {tema_extra.strip()}"
    if transcricao:
        contexto += f'\nTranscrição real da fala no vídeo: "{transcricao}"'

    estrategia = analyzer.gerar_estrategia_conteudo_dark(contexto)
    registro = storage.registrar_video(
        nome_original=arquivo.filename or f"video_{uid}.mp4",
        caminho_video_pronto=caminho_saida,
        transcricao=transcricao,
        estrategia=estrategia,
    )

    notifier.enviar_alerta_estrategia(estrategia, video_id=registro["id"])
    return RedirectResponse(url=f"/?id={registro['id']}&msg=processado", status_code=303)


@app.post("/api/videos/{video_id}/aprovar")
def aprovar_video(video_id: str, estrategia: str = Form(...)):
    ok = storage.atualizar_status(video_id, "aprovado", estrategia_editada=estrategia)
    if not ok:
        raise HTTPException(status_code=404, detail="Vídeo não encontrado.")
    return RedirectResponse(url=f"/?id={video_id}&msg=aprovado", status_code=303)


@app.post("/api/videos/{video_id}/descartar")
def descartar_video(video_id: str):
    item = storage.buscar_por_id(video_id)
    if not item:
        raise HTTPException(status_code=404, detail="Vídeo não encontrado.")

    caminho_relativo = item.get("caminho_video_pronto")
    if caminho_relativo:
        caminho_alvo = os.path.abspath(caminho_relativo)
        base_outputs = os.path.abspath("outputs")
        if os.path.commonpath([base_outputs, caminho_alvo]) == base_outputs and os.path.isfile(caminho_alvo):
            try:
                os.remove(caminho_alvo)
            except OSError:
                pass

    storage.atualizar_status(video_id, "descartado")
    return RedirectResponse(url="/?msg=descartado", status_code=303)