import PIL.Image

if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

from moviepy.editor import VideoFileClip

class VideoEditor:
    def preparar_reels_dark(self, caminho_video_entrada, caminho_video_saida):
        """Pega o vídeo bruto, corta para formato vertical 9:16 focado no centro e exporta."""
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
            
            clip_final.write_videofile(caminho_video_saida, codec="libx264", audio_codec="aac", fps=30)
            
            clip.close()
            clip_final.close()
            
            print("🎬 Vídeo editado e convertido para Reels com sucesso!")
            return True
        except Exception as e:
            print(f"❌ Erro ao editar o vídeo: {e}")
            return False