FROM nginx:1.28-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html status.html style.css app.js status.js /usr/share/nginx/html/
EXPOSE 80
