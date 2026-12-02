import os
import numpy as np
import PIL.Image
import PIL.ImageDraw
import PIL.ImageFont

if not hasattr(PIL.Image, "ANTIALIAS"):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

from moviepy.editor import VideoFileClip


def _carregar_fonte(tamanho: int):
    caminhos_fonte = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/seguisb.ttf",
        "C:/Windows/Fonts/DejaVuSans-Bold.ttf",
    ]
    for caminho in caminhos_fonte:
        if os.path.isfile(caminho):
            try:
                return PIL.ImageFont.truetype(caminho, tamanho)
            except OSError:
                pass
    return PIL.ImageFont.load_default()


class VideoEditor:
    def _aplicar_acabamento_quadro(self, frame: np.ndarray, gancho_topo: str, assinatura: str) -> np.ndarray:
        arr_limpo = np.ascontiguousarray(frame, dtype=np.uint8)
        img = PIL.Image.fromarray(arr_limpo, mode="RGB")
        largura, altura = img.size

        img = img.point(lambda p: int(p * 0.88))
        draw = PIL.ImageDraw.Draw(img, "RGBA")

        if gancho_topo and gancho_topo.strip():
            texto_gancho = gancho_topo.strip().upper()
            fonte_gancho = _carregar_fonte(46)
            bbox = draw.textbbox((0, 0), texto_gancho, font=fonte_gancho)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            pad_x, pad_y = 28, 16
            box_w = min(largura - 60, tw + pad_x * 2)
            box_h = th + pad_y * 2
            bx1 = (largura - box_w) // 2
            by1 = int(altura * 0.11)
            bx2 = bx1 + box_w
            by2 = by1 + box_h

            draw.rounded_rectangle([bx1, by1, bx2, by2], radius=16, fill=(10, 14, 23, 215), outline=(56, 189, 248, 180), width=2)
            tx = bx1 + (box_w - tw) // 2
            ty = by1 + (box_h - th) // 2 - 2
            draw.text((tx, ty), texto_gancho, font=fonte_gancho, fill=(248, 250, 252, 255))

        if assinatura and assinatura.strip():
            texto_marca = assinatura.strip().upper()
            fonte_marca = _carregar_fonte(24)
            bbox_m = draw.textbbox((0, 0), texto_marca, font=fonte_marca)
            mw = bbox_m[2] - bbox_m[0]
            mx = largura - mw - 36
            my = int(altura * 0.88)
            draw.text((mx + 2, my + 2), texto_marca, font=fonte_marca, fill=(0, 0, 0, 200))
            draw.text((mx, my), texto_marca, font=fonte_marca, fill=(226, 232, 240, 175))

        return np.asarray(img, dtype=np.uint8)

    def preparar_reels_dark(
        self,
        caminho_video_entrada: str,
        caminho_video_saida: str,
        gancho_topo: str = "",
        assinatura: str = "PIONEIRO INVEST",
    ) -> bool:
        clip = None
        clip_vertical = None
        clip_redimensionado = None
        clip_final = None
        try:
            os.makedirs(os.path.dirname(caminho_video_saida) or ".", exist_ok=True)
            clip = VideoFileClip(caminho_video_entrada)
            largura, altura = clip.size
            if not largura or not altura:
                return False

            alvo_proporcao = 9 / 16
            proporcao_atual = largura / altura

            if proporcao_atual > alvo_proporcao:
                nova_largura = int(altura * alvo_proporcao)
                nova_largura -= nova_largura % 2
                x_centro = largura / 2
                x1 = max(0, int(x_centro - (nova_largura / 2)))
                x2 = min(largura, x1 + nova_largura)
                clip_vertical = clip.crop(x1=x1, y1=0, x2=x2, y2=altura)
            else:
                nova_altura = int(largura / alvo_proporcao)
                nova_altura -= nova_altura % 2
                y_centro = altura / 2
                y1 = max(0, int(y_centro - (nova_altura / 2)))
                y2 = min(altura, y1 + nova_altura)
                clip_vertical = clip.crop(x1=0, y1=y1, x2=largura, y2=y2)

            clip_redimensionado = clip_vertical.resize(newsize=(1080, 1920))
            clip_final = clip_redimensionado.fl_image(
                lambda frame: self._aplicar_acabamento_quadro(frame, gancho_topo=gancho_topo, assinatura=assinatura)
            )

            clip_final.write_videofile(
                caminho_video_saida,
                codec="libx264",
                audio_codec="aac",
                fps=30,
                preset="fast",
                logger=None,
            )
            return True
        except Exception as e:
            print(f"Erro preparar_reels_dark: {e}")
            return False
        finally:
            if clip_final is not None:
                clip_final.close()
            if clip_redimensionado is not None:
                clip_redimensionado.close()
            if clip_vertical is not None:
                clip_vertical.close()
            if clip is not None:
                clip.close()

    def extrair_audio(self, caminho_video: str, caminho_audio_saida: str = "outputs/audio_temp.mp3") -> bool:
        clip = None
        try:
            pasta_saida = os.path.dirname(caminho_audio_saida)
            if pasta_saida:
                os.makedirs(pasta_saida, exist_ok=True)

            clip = VideoFileClip(caminho_video)
            if clip.audio is None:
                return False

            clip.audio.write_audiofile(caminho_audio_saida, logger=None)
            return True
        except Exception as e:
            print(f"Erro extrair_audio: {e}")
            return False
        finally:
            if clip is not None:
                clip.close()