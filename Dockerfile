FROM python:3.11-slim AS build
WORKDIR /app
COPY flowershop/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=build /install/ /usr/local/
COPY flowershop/ .
EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate && exec python manage.py runserver 0.0.0.0:8000 --noreload"]
