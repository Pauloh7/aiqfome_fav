.PHONY: test start stop clean


# Subir os containers de teste
start:
	@echo "Subindo containers"
	docker-compose up -d --build

# Rodar os testes dentro do container da API
test: start
	@echo "Rodando os testes..."
	docker exec -e PYTHONPATH=/app -it api_aiqfome_fav poetry run pytest -s
	$(MAKE) stop  # Para os containers após os testes
	
# Derrubar os containers depois dos testes
stop:
	@echo "Derrubando containers..."
	docker-compose down

# Remover volumes e redes (opcional)
clean:
	@echo "Limpando volumes e redes..."
	docker-compose down -v --remove-orphans