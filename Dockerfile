# Use a small Python runtime as the starting image.
FROM python:3.12-slim

# Skip bytecode files and flush logs immediately for container log collectors.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Relative paths in COPY, RUN and CMD now resolve under /app.
WORKDIR /app

# Install compiler tools for dependencies with native extensions. Remove package
# lists in the same layer.
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy the project metadata, entry points, sample data and Python package into the
# image.
COPY pyproject.toml README.md ./
COPY api.py app.py main.py ./
COPY data ./data
COPY scripts ./scripts
COPY src ./src

# Install the local package with API and vector dependencies. Streamlit is a
# separate optional extra.
RUN pip install --upgrade pip \
    && pip install ".[api,vector]"

# Document the default port. The host or cloud service configures port mapping.
EXPOSE 8000

# Start the FastAPI app in api.py. The shell uses PORT when set and defaults to
# 8000.
CMD ["sh", "-c", "uvicorn api:app --host 0.0.0.0 --port ${PORT:-8000}"]

