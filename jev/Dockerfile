# Laya (modèle de décision de type Jev, open source) servi par laya-serve, processeur seul
FROM python:3.11-slim
# PyTorch CPU d'abord : évite de télécharger les bibliothèques CUDA
RUN pip install --no-cache-dir torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir "laya[serve]==0.5.13"
# Poids téléchargés au premier démarrage dans le cache monté (models/hf)
ENV HF_HOME=/hf \
    LAYA_DEVICE=cpu \
    LAYA_MODELS=multilingual \
    LAYA_DEFAULT_MODEL=multilingual \
    LAYA_MAX_LOADED=1 \
    LAYA_PRELOAD=1 \
    LAYA_PORT=8000
EXPOSE 8000
ENTRYPOINT ["laya-serve"]
