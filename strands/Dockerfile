# Strands Decider 2B (modèle de décision de type Jev, open source), processeur seul
FROM python:3.11-slim
# PyTorch CPU d'abord : évite de télécharger les bibliothèques CUDA
RUN pip install --no-cache-dir torch==2.15.0 torchvision --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir "strands-decider==0.4.0"
# Poids téléchargés au premier démarrage dans le cache monté (models/hf)
ENV HF_HOME=/hf
EXPOSE 8000
ENTRYPOINT ["strands-decider", "serve"]
CMD ["StrandsAgents/strands-decider-2B-qwen3.5-v1-2610", "--host", "0.0.0.0", "--port", "8000", "--device", "cpu"]
