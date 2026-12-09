#!/bin/sh
# Lance un outil de llama.cpp dans le conteneur, comme un exécutable local (LLAMA_EXE).
# L'outil est donné par le nom du lien : llama-completion.sh -> llama-completion.
# Le dépôt est monté au même chemin, en lecture seule ; aucun accès réseau.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUTIL="$(basename "$0" .sh)"
[ "$OUTIL" = "llama" ] && OUTIL=llama-cli
exec docker run --rm --network none \
    -v "$ROOT:$ROOT:ro" -w "$ROOT" --entrypoint "$OUTIL" \
    "${OLALA_IMAGE:-olala-llama:7c8d1e7}" "$@"
