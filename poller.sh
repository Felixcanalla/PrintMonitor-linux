#!/bin/sh

echo "Esperando a PostgreSQL en $DB_HOST:$DB_PORT..."

while ! nc -z "$DB_HOST" "$DB_PORT"; do
  sleep 1
done

echo "PostgreSQL disponible."
echo "Iniciando poller..."

while true; do
  echo "Ejecutando poll_printers..."
  python manage.py poll_printers
  echo "Esperando 60 segundos para la próxima ejecución..."
  sleep 60
done
