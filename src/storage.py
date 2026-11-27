import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional


class StorageManager:
    def __init__(self, caminho_arquivo: str = "outputs/fila_revisao.json"):
        self.caminho_arquivo = caminho_arquivo
        os.makedirs(os.path.dirname(self.caminho_arquivo), exist_ok=True)
        if not os.path.exists(self.caminho_arquivo):
            self._salvar([])

    def _ler(self) -> List[Dict]:
        try:
            with open(self.caminho_arquivo, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _salvar(self, dados: List[Dict]) -> None:
        with open(self.caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)

    def registrar_video(
        self,
        nome_original: str,
        caminho_video_pronto: str,
        transcricao: str,
        estrategia: str,
    ) -> Dict:
        itens = self._ler()
        novo_item = {
            "id": uuid.uuid4().hex[:8],
            "nome_original": nome_original,
            "video_url": f"/{caminho_video_pronto.replace(os.sep, '/')}",
            "caminho_arquivo": caminho_video_pronto,
            "transcricao": transcricao,
            "estrategia": estrategia,
            "status": "pendente",
            "criado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
        }
        itens.insert(0, novo_item)
        self._salvar(itens)
        return novo_item

    def listar_todos(self) -> List[Dict]:
        return self._ler()

    def buscar_por_id(self, video_id: str) -> Optional[Dict]:
        for item in self._ler():
            if item["id"] == video_id:
                return item
        return None

    def atualizar_status(
        self, video_id: str, novo_status: str, estrategia_editada: Optional[str] = None
    ) -> bool:
        itens = self._ler()
        alterado = False
        for item in itens:
            if item["id"] == video_id:
                item["status"] = novo_status
                if estrategia_editada is not None:
                    item["estrategia"] = estrategia_editada
                alterado = True
                break
        if alterado:
            self._salvar(itens)
        return alterado