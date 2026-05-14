import os
from PIL import Image, ImageStat

# Definição das pastas base
PASTA_ENTRADA = 'entrada'
PASTA_SAIDA = 'saida'

os.makedirs(PASTA_ENTRADA, exist_ok=True)
os.makedirs(PASTA_SAIDA, exist_ok=True)

def converter_imagem_interativo():
    arquivos = [f for f in os.listdir(PASTA_ENTRADA) if os.path.isfile(os.path.join(PASTA_ENTRADA, f))]
    
    if not arquivos:
        print("Nenhuma imagem encontrada na pasta 'entrada'. Coloque um arquivo lá e tente novamente.")
        return

    print("\n=== ARQUIVOS DISPONÍVEIS ===")
    for indice, arquivo in enumerate(arquivos):
        print(f"[{indice + 1}] {arquivo}")
    print("============================\n")

    escolha = input("Digite o número do arquivo que deseja converter: ")
    
    try:
        indice_escolhido = int(escolha) - 1
        if indice_escolhido < 0 or indice_escolhido >= len(arquivos):
            print("❌ Escolha inválida. O script foi encerrado.")
            return
        arquivo_selecionado = arquivos[indice_escolhido]
    except ValueError:
        print("❌ Por favor, digite apenas números. O script foi encerrado.")
        return

    nome_pasta_cliente = input("\nDigite o nome da pasta para salvar (ex: auto escola fulano): ")
    
    caminho_imagem_original = os.path.join(PASTA_ENTRADA, arquivo_selecionado)
    caminho_pasta_destino = os.path.join(PASTA_SAIDA, nome_pasta_cliente)
    os.makedirs(caminho_pasta_destino, exist_ok=True)
    
    nome_sem_extensao = os.path.splitext(arquivo_selecionado)[0]

    try:
        with Image.open(caminho_imagem_original) as img:
            print(f"\nProcessando: {arquivo_selecionado}...")
            
            # --- TRATAMENTO INTELIGENTE DE TRANSPARÊNCIA E CONTRASTE ---
            if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                img_rgba = img.convert("RGBA")
                
                # 1. Separa a imagem em Tons de Cinza e pega o canal de Transparência (Alpha)
                imagem_cinza = img_rgba.convert('L')
                canal_alpha = img_rgba.split()[3]
                
                # 2. Calcula a luminosidade apenas da parte que NÃO é transparente
                estatisticas = ImageStat.Stat(imagem_cinza, mask=canal_alpha)
                # Se a imagem for totalmente transparente, evita erro de divisão por zero
                luminosidade_media = estatisticas.mean[0] if estatisticas.count[0] > 0 else 255
                
                # 3. Decide a cor do fundo: se for maior que 128 é claro, se menor é escuro
                if luminosidade_media > 128:
                    cor_fundo = (0, 0, 0) # Fundo Preto
                    print("   -> Logo clara detectada. Aplicando fundo PRETO no JPEG.")
                else:
                    cor_fundo = (255, 255, 255) # Fundo Branco
                    print("   -> Logo escura detectada. Aplicando fundo BRANCO no JPEG.")
                
                # Cria o fundo e cola a imagem por cima
                fundo = Image.new('RGB', img_rgba.size, cor_fundo)
                fundo.paste(img_rgba, (0, 0), img_rgba)
                img_jpeg_base = fundo
            else:
                img_jpeg_base = img.convert('RGB')
            # -----------------------------------------------------------
            
            # Salva o JPEG
            img_jpeg = img_jpeg_base.resize((207, 100), Image.Resampling.LANCZOS)
            caminho_jpeg = os.path.join(caminho_pasta_destino, f"207x100_{nome_sem_extensao}.jpg")
            img_jpeg.save(caminho_jpeg, 'JPEG', quality=95)
            
            # Salva o PNG
            img_png = img.resize((230, 122), Image.Resampling.LANCZOS)
            caminho_png = os.path.join(caminho_pasta_destino, f"230x122_{nome_sem_extensao}.png")
            img_png.save(caminho_png, 'PNG')

        print(f"✅ Sucesso! As imagens foram salvas na pasta: {caminho_pasta_destino}")
        
    except Exception as e:
        print(f"❌ Erro ao processar a imagem: {e}")

if __name__ == "__main__":
    converter_imagem_interativo()