# llama.cpp avec prise en charge d'Olala (fork OVHai-LLM), compilé pour processeur seul
FROM ubuntu:24.04 AS build
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential cmake git ca-certificates libgomp1 \
    && rm -rf /var/lib/apt/lists/*
# Commit figé pour un build reproductible
ARG LLAMA_COMMIT=7c8d1e7d9b1f
RUN git clone https://github.com/OVHai-LLM/llama.cpp.git /src \
    && git -C /src checkout ${LLAMA_COMMIT}
WORKDIR /src
# GGML_NATIVE=OFF + variantes : le binaire choisit AVX2 / AVX-512 au lancement
RUN cmake -B build -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF \
        -DGGML_NATIVE=OFF -DGGML_BACKEND_DL=ON -DGGML_CPU_ALL_VARIANTS=ON \
    && cmake --build build -j 8 --target llama-cli llama-completion llama-bench llama-server
# -a : garde les liens symboliques des bibliothèques (.so.0)
RUN mkdir -p /out && cp -a build/bin/llama-* build/bin/*.so* /out/

FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /out/ /app/
ENV LD_LIBRARY_PATH=/app PATH=/app:$PATH
WORKDIR /app
ENTRYPOINT ["llama-cli"]
