FROM postgres:16-alpine
# Scripts in this folder run once, when the data volume is empty.
COPY init.sql /docker-entrypoint-initdb.d/
EXPOSE 5432
