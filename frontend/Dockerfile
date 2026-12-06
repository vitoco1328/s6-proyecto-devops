# Imagen oficial de Nginx basada en Alpine, según la arquitectura solicitada.
FROM nginx:alpine

# Copia la interfaz web estática al directorio público de Nginx.
COPY frontend/src/ /usr/share/nginx/html/

# Configura Nginx como proxy inverso hacia el servicio api de Compose.
COPY config/nginx.conf /etc/nginx/conf.d/default.conf

# Puerto HTTP interno del contenedor frontend.
EXPOSE 80

# Mantiene Nginx en primer plano para que Docker supervise el proceso.
CMD ["nginx", "-g", "daemon off;"]
