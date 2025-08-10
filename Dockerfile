# Usar Python como base
FROM python:3.11-slim

# Atualizar pacotes e instalar dependências básicas
RUN apt-get update && apt-get install -y curl

# Instalar o Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="${PATH}:/root/.local/bin"

# Criar e definir diretório de trabalho
WORKDIR /app

# Copiar todos os arquivos do projeto para dentro do container
COPY . /app/

# Garantir que o Poetry reconhece o pacote
RUN poetry install --no-interaction --no-root




# Copia o entrypoint para um caminho fixo do sistema
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

# Normaliza EOL e concede execução
RUN sed -i 's/\r$//' /usr/local/bin/docker-entrypoint.sh \
 && chmod +x /usr/local/bin/docker-entrypoint.sh



ENV PYTHONPATH=/app/src
# Tornar o script executável
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
# Expor a porta do FastAPI
EXPOSE 8000