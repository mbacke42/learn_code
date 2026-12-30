# Apprendre Python, dans un conteneur.
# Python 3.11, Java 17 pour Spark, et toutes les bibliothèques des leçons.
FROM python:3.11-slim-bookworm

# Java pour PySpark ; libgomp1 pour XGBoost ; git pour les leçons Git
RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless libgomp1 git \
    && rm -rf /var/lib/apt/lists/*

# Le chemin de Java ne dépend pas du processeur (Intel ou puce Apple)
RUN ln -s "$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")" /opt/java
ENV JAVA_HOME=/opt/java \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Les bibliothèques d'abord : cette étape reste en cache tant que requirements.txt ne change pas
COPY requirements.txt .
# Si le réseau est lent, pip attend plus longtemps et réessaie ; ce qui est déjà téléchargé reste dans un cache
# de Docker (hors de l'image) : après un échec, la construction suivante ne retélécharge pas tout.
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --default-timeout=120 --retries 10 -r requirements.txt

# Un utilisateur sans droits particuliers : le code tapé dans l'application s'exécute avec ses droits
RUN useradd --create-home eleve \
    && mkdir -p /sauvegarde \
    && chown eleve /app /sauvegarde
COPY --chown=eleve . .
USER eleve

# UMAP compile son code au premier usage (numba). On le fait une fois ici et on garde le résultat
# dans un dossier à soi : sans ça, chaque exécution recompilerait et dépasserait le temps permis.
# On prépare aussi le cache des polices de Matplotlib.
ENV NUMBA_CACHE_DIR=/home/eleve/.cache/numba \
    MPLCONFIGDIR=/home/eleve/.cache/matplotlib
RUN python -c "import matplotlib.pyplot" \
    && python -c "import numpy as np, umap; umap.UMAP(random_state=0).fit_transform(np.random.default_rng(0).normal(size=(200, 6)))"

ENV HOTE=0.0.0.0 \
    KERAS_BACKEND=jax \
    PORT=8765 \
    DOSSIER_SAUVEGARDE=/sauvegarde \
    MPLBACKEND=Agg
EXPOSE 8765
VOLUME /sauvegarde

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/')" || exit 1

CMD ["python", "app.py", "--sans-navigateur"]
