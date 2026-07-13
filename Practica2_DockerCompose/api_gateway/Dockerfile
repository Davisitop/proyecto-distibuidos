FROM nginx:stable-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html
COPY styles.css /usr/share/nginx/html/styles.css
COPY users.html /usr/share/nginx/html/users.html
COPY orders.html /usr/share/nginx/html/orders.html
COPY books.html /usr/share/nginx/html/books.html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
