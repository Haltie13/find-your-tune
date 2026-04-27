# 1. Wybieramy lekki obraz bazowy z Pythonem
FROM python:3.10-slim

# 2. Ustawiamy katalog roboczy wewnątrz kontenera
WORKDIR /app

# 3. Kopiujemy plik z listą bibliotek
COPY requirements.txt .

# 4. Instalujemy biblioteki (bez zapisywania cache, żeby obraz był lżejszy)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Kopiujemy Twój kod (main.py) do kontenera
COPY main.py .

# 6. Informujemy, na jakim porcie będzie działać aplikacja
EXPOSE 8000

# 7. Komenda startowa - uruchamiamy uvicorn
# 0.0.0.0 jest konieczne, aby serwer był widoczny poza kontenerem
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]