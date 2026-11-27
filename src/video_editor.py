import os
import PIL.Image

if not hasattr(PIL.Image, "ANTIALIAS"):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

from moviepy.editor import VideoFileClip


class VideoEditor:
    def preparar_reels_dark(self, caminho_video_entrada, caminho_video_saida):
        """Pega o vídeo bruto, corta para formato vertical 9:16 focado no centro e exporta."""
        clip = None
        clip_vertical = None
        clip_final = None
        try:
            clip = VideoFileClip(caminho_video_entrada)
            largura, altura = clip.size

            # Cálculo para formato vertical 9:16
            nova_largura = int(altura * (9 / 16))
            x_centro = largura / 2
            x1 = x_centro - (nova_largura / 2)
            x2 = x_centro + (nova_largura / 2)

            clip_vertical = clip.crop(x1=x1, y1=0, x2=x2, y2=altura)
            clip_final = clip_vertical.resize(height=1920)

            clip_final.write_videofile(
                caminho_video_saida,
                codec="libx264",
                audio_codec="aac",
                fps=30,
            )

            print("🎬 Vídeo editado e convertido para Reels com sucesso!")
            return True
        except Exception as e:
            print(f"❌ Erro ao editar o vídeo: {e}")
            return False
        finally:
            if clip_final is not None:
                clip_final.close()
            if clip_vertical is not None:
                clip_vertical.close()
            if clip is not None:
                clip.close()

    def extrair_audio(self, caminho_video: str, caminho_audio_saida: str = "outputs/audio_temp.mp3") -> bool:
        """Extrai a faixa de áudio do vídeo em formato leve para envio ao Whisper."""
        clip = None
        try:
            pasta_saida = os.path.dirname(caminho_audio_saida)
            if pasta_saida:
                os.makedirs(pasta_saida, exist_ok=True)

            clip = VideoFileClip(caminho_video)
            if clip.audio is None:
                print("⚠️ O vídeo não possui faixa de áudio para transcrição.")
                return False

            clip.audio.write_audiofile(caminho_audio_saida, logger=None)
            print("🎙️ Áudio extraído com sucesso para transcrição.")
            return True
        except Exception as e:
            print(f"❌ Erro ao extrair áudio: {e}")
            return False
        finally:
            if clip is not None:
                clip.close()