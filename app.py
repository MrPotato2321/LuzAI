from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import random
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import platform
import subprocess
import os
import re
from pathlib import Path

app = Flask(__name__)
CORS(app)

# Pasta onde arquivos gerados (PDFs) ficam temporariamente
GENERATED_DIR = os.path.join(os.path.dirname(__file__), "generated")
Path(GENERATED_DIR).mkdir(parents=True, exist_ok=True)

def definir_series_reps(dados):
    imc = dados.get("imc", 0)
    if dados.get("fuma", "não") == "sim" or imc >= 30:
        return {"séries": 2, "repetições": "8-10", "intensidade": "leve"}
    if dados.get("nivel", "iniciante") == "iniciante":
        return {"séries": 3, "repetições": "10-12", "intensidade": "moderada"}
    if dados.get("nivel") == "intermediário":
        return {"séries": 4, "repetições": "10-15", "intensidade": "média"}
    return {"séries": 4, "repetições": "12-20", "intensidade": "alta"}

def gerar_treino(dados_usuario, exercicios):
    peso = float(dados_usuario.get("peso", 0))
    altura = float(dados_usuario.get("altura", 1))
    intensidade = dados_usuario.get("intensidade", "médio").lower()
    local = dados_usuario.get("local", "casa").lower()

    imc = peso / (altura ** 2) if altura > 0 else 0

    if imc < 18.5:
        objetivo = "hipertrofia"
    elif imc < 25:
        objetivo = "manutenção"
    else:
        objetivo = "perda de peso"

    qtd_exercicios = {"leve": 4, "médio": 6, "pesado": 8}.get(intensidade, 6)

    treino = {}
    for grupo, tipos in exercicios.items():
        opcoes = []

        if objetivo == "manutenção":
            opcoes += tipos.get("hipertrofia", [])
            opcoes += tipos.get("perda de peso", [])
        else:
            opcoes += tipos.get(objetivo, [])

        if local in tipos:
            opcoes += tipos.get(local, [])
        else:
            if local == "academia" and "casa" in tipos:
                opcoes += tipos.get("casa", [])

        if "mobilidade" in tipos and random.random() < 0.5:
            mob = tipos.get("mobilidade", [])
            if mob:
                opcoes += random.sample(mob, min(2, len(mob)))

        cleaned = []
        seen = set()
        for item in opcoes:
            if item is None:
                continue
            s = str(item).strip()
            if not s:
                continue
            if s not in seen:
                seen.add(s)
                cleaned.append(s)

        if not cleaned:
            flat = []
            for v in tipos.values():
                if isinstance(v, list):
                    for it in v:
                        if it is None:
                            continue
                        s = str(it).strip()
                        if s:
                            flat.append(s)
            cleaned = list(dict.fromkeys(flat))

        k = min(qtd_exercicios, len(cleaned))
        treino[grupo] = random.sample(cleaned, k) if k > 0 else []

    return {"objetivo": objetivo, "intensidade": intensidade, "IMC": round(imc, 1), "treino": treino}

def carregar_exercicios():
    try:
        with open("exercicios.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Erro ao carregar exercícios: {e}")
        return {}

def gerar_pdf(dados_usuario, treino_final, caminho_arquivo="treino_personalizado.pdf"):
    # garante que o diretório do arquivo existe
    pasta = os.path.dirname(caminho_arquivo)
    if pasta and not os.path.exists(pasta):
        os.makedirs(pasta, exist_ok=True)

    doc = SimpleDocTemplate(caminho_arquivo, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("<b>Treino Personalizado</b>", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Nome: {dados_usuario.get('nome', '---')}", styles["Normal"]))
    story.append(Paragraph(f"Idade: {dados_usuario.get('idade', '---')}", styles["Normal"]))
    story.append(Paragraph(f"Peso: {dados_usuario.get('peso', '---')} kg", styles["Normal"]))
    story.append(Paragraph(f"Altura: {dados_usuario.get('altura', '---')} m", styles["Normal"]))
    story.append(Paragraph(f"IMC: {treino_final.get('IMC', '---')}", styles["Normal"]))
    story.append(Paragraph(f"Objetivo: {treino_final.get('objetivo', '---').capitalize()}", styles["Normal"]))
    story.append(Paragraph(f"Intensidade: {treino_final.get('intensidade', '---').capitalize()}", styles["Normal"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>Plano de Treino:</b>", styles["Heading2"]))
    story.append(Spacer(1, 6))
    treino_dict = treino_final.get("treino", {})
    for grupo, exercicios in treino_dict.items():
        story.append(Paragraph(f"<b>{grupo.upper()}</b>", styles["Heading3"]))
        if not exercicios:
            story.append(Paragraph("- Nenhum exercício disponível para este grupo.", styles["Normal"]))
        else:
            for ex in exercicios:
                if ex and str(ex).strip():
                    story.append(Paragraph(f"- {ex}", styles["Normal"]))
        story.append(Spacer(1, 6))

    doc.build(story)
    return caminho_arquivo


@app.route('/')
def index():
    # Serve a página inicial
    return send_from_directory(os.path.dirname(__file__), 'PagInicial.html')


@app.route('/treino.html')
def treino_page():
    return send_from_directory(os.path.dirname(__file__), 'treino.html')


@app.route('/fotos/<path:filename>')
def fotos(filename):
    # Serve imagens da pasta fotos
    fotos_dir = os.path.join(os.path.dirname(__file__), 'fotos')
    return send_from_directory(fotos_dir, filename)

@app.route('/gerar-treino', methods=['POST'])
def criar_treino():
    dados = request.json
    exercicios = carregar_exercicios()
    treino = gerar_treino(dados, exercicios)
    series_reps = definir_series_reps(dados)
    treino.update(series_reps)
    return jsonify(treino)

@app.route('/gerar-pdf', methods=['POST'])
def criar_pdf():
    dados = request.json
    exercicios = carregar_exercicios()
    treino = gerar_treino(dados, exercicios)
    series_reps = definir_series_reps(dados)
    treino.update(series_reps)
    
    # Gera um nome único e seguro para o PDF baseado no nome do usuário
    raw_name = f"treino_{dados.get('nome', 'personalizado')}_{random.randint(1000, 9999)}"
    # sanitiza: mantém letras, números, _, - e .
    safe_base = re.sub(r'[^A-Za-z0-9_.-]', '_', raw_name)
    safe_base = safe_base[:80]
    nome_arquivo = f"{safe_base}.pdf"
    caminho_arquivo = os.path.join(GENERATED_DIR, nome_arquivo)
    
    try:
        pdf_path = gerar_pdf(dados, treino, caminho_arquivo)
        return jsonify({
            "success": True,
            "arquivo": nome_arquivo,
            "message": "PDF gerado com sucesso"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Erro ao gerar PDF: {str(e)}"
        }), 500

@app.route('/download-pdf/<nome_arquivo>')
def download_pdf(nome_arquivo):
    # Serve os PDFs gerados a partir de GENERATED_DIR
    safe_name = re.sub(r'[^A-Za-z0-9_.-]', '_', nome_arquivo)[:120]
    filepath = os.path.join(GENERATED_DIR, safe_name)
    if not os.path.isfile(filepath):
        return jsonify({
            "success": False,
            "message": "Arquivo não encontrado"
        }), 404
    try:
        resp = send_from_directory(GENERATED_DIR, safe_name, as_attachment=True)
        # ajuda heurísticas e navegadores
        resp.headers['X-Content-Type-Options'] = 'nosniff'
        return resp
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Erro ao baixar arquivo: {str(e)}"
        }), 404


# Catch-all para servir arquivos estáticos que existam no diretório do projeto,
# na pasta `fotos/` ou na pasta `generated/`. Isso ajuda quando o deploy static
# tenta acessar `/treino.html` ou outras páginas diretamente.
@app.route('/<path:filename>')
def serve_static_file(filename):
    root = os.path.dirname(__file__)
    # caminho direto no root
    candidate = os.path.join(root, filename)
    if os.path.isfile(candidate):
        return send_from_directory(root, filename)

    # procurar em generated/
    candidate = os.path.join(GENERATED_DIR, filename)
    if os.path.isfile(candidate):
        return send_from_directory(GENERATED_DIR, filename)

    # procurar em fotos/
    fotos_dir = os.path.join(root, 'fotos')
    candidate = os.path.join(fotos_dir, filename)
    if os.path.isfile(candidate):
        return send_from_directory(fotos_dir, filename)

    # se não encontrou, retorna 404 com mensagem simples (logs no Railway ajudam a debugar)
    return jsonify({"error": "Not found", "file": filename}), 404

if __name__ == '__main__':
    # Usa PORT do ambiente (Railway fornece a variável PORT)
    port = int(os.environ.get("PORT", 5000))
    debug_env = os.environ.get("FLASK_DEBUG", "1")
    debug = debug_env == "1" or debug_env.lower() == "true"
    app.run(host='0.0.0.0', port=port, debug=debug)