#!/bin/bash

# Crear usuarios
echo "Creando usuarios..."
curl -X POST "http://localhost:8000/users/" \
     -H "Content-Type: application/json" \
     -d '{"username": "ursula", "email": "ursula@acme.com"}'

curl -X POST "http://localhost:8000/users/" \
     -H "Content-Type: application/json" \
     -d '{"username": "kevin", "email": "kevin@acme.com"}'

curl -X POST "http://localhost:8000/users/" \
     -H "Content-Type: application/json" \
     -d '{"username": "maria", "email": "maria@acme.com"}'

curl -X POST "http://localhost:8000/users/" \
     -H "Content-Type: application/json" \
     -d '{"username": "juan", "email": "juan@acme.com"}'

curl -X POST "http://localhost:8000/users/" \
     -H "Content-Type: application/json" \
     -d '{"username": "ana", "email": "ana@acme.com"}'

# Crear categorías
echo "Creando categorías..."
curl -X POST "http://localhost:8000/categories/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Electronics", "description": "Dispositivos electrónicos", "parentId": null}'

curl -X POST "http://localhost:8000/categories/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptops", "description": "Computadoras portátiles", "parentId": 1}'

curl -X POST "http://localhost:8000/categories/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Books", "description": "Libros y literatura", "parentId": null}'

# Crear productos
echo "Creando productos..."
curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop Dell", "description": "Laptop potente para trabajo", "price": 1200.0, "categoryId": "1"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de Python", "description": "Guía completa de Python", "price": 25.0, "categoryId": "3"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop HP", "description": "Laptop económico para uso diario", "price": 800.0, "categoryId": "1"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de JavaScript", "description": "Guía completa de JavaScript", "price": 30.0, "categoryId": "3"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop MacBook", "description": "Laptop de alta gama para profesionales", "price": 2000.0, "categoryId": "1"}' 

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de C++", "description": "Guía completa de C++", "price": 35.0, "categoryId": "3"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop Lenovo", "description": "Laptop versátil para estudiantes", "price": 900.0, "categoryId": "1"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de Java", "description": "Guía completa de Java", "price": 28.0, "categoryId": "3"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop Asus", "description": "Laptop para gaming y multimedia", "price": 1500.0, "categoryId": "1"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de Ruby", "description": "Guía completa de Ruby", "price": 22.0, "categoryId": "3"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop Acer", "description": "Laptop económico para estudiantes", "price": 700.0, "categoryId": "1"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de Go", "description": "Guía completa de Go", "price": 27.0, "categoryId": "3"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop Microsoft Surface", "description": "Laptop híbrido para trabajo y entretenimiento", "price": 1300.0, "categoryId": "1"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Libro de Swift", "description": "Guía completa de Swift", "price": 24.0, "categoryId": "3"}'

curl -X POST "http://localhost:8000/products/" \
     -H "Content-Type: application/json" \
     -d '{"name": "Laptop Razer", "description": "Laptop para gaming de alta gama", "price": 1800.0, "categoryId": "1"}'

# Crear reseñas
echo "Creando reseñas..."
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 5, "comment": "Excelente laptop, muy rápida", "productId": 1, "userId": 1}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 4, "comment": "Buen libro, pero un poco básico", "productId": 2, "userId": 2}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 3, "comment": "El laptop es bueno pero se calienta mucho", "productId": 1, "userId": 3}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 5, "comment": "Me encantó el libro, muy completo y fácil de entender", "productId": 2, "userId": 4}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 2, "comment": "El laptop no cumplió mis expectativas, esperaba más por el precio", "productId": 1, "userId": 5}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 4, "comment": "El libro es bueno pero algunos temas podrían ser más profundos", "productId": 2, "userId": 1}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 5, "comment": "Excelente laptop, la mejor que he tenido", "productId": 1, "userId": 2}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 3, "comment": "El libro es bueno pero algunos ejemplos podrían ser más claros", "productId": 2, "userId": 3}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 4, "comment": "El laptop es bueno pero la batería dura poco", "productId": 1, "userId": 4}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 5, "comment": "Me encantó el libro, muy completo y bien explicado", "productId": 2, "userId": 5}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 4, "comment": "El laptop es bueno pero el diseño podría ser mejor", "productId": 1, "userId": 1}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 3, "comment": "El libro es bueno pero algunos capítulos podrían ser más detallados", "productId": 2, "userId": 2}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 5, "comment": "Excelente laptop, la mejor que he tenido", "productId": 1, "userId": 3}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 4, "comment": "El libro es bueno pero algunos temas podrían ser más profundos", "productId": 2, "userId": 4}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 3, "comment": "El laptop es bueno pero se calienta mucho", "productId": 1, "userId": 5}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 5, "comment": "Me encantó el libro, muy completo y fácil de entender", "productId": 2, "userId": 1}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 4, "comment": "El laptop es bueno pero la batería dura poco", "productId": 1, "userId": 2}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 3, "comment": "El libro es bueno pero algunos ejemplos podrían ser más claros", "productId": 2, "userId": 3}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 5, "comment": "Excelente laptop, la mejor que he tenido", "productId": 1, "userId": 4}'
curl -X POST "http://localhost:8000/reviews/" \
     -H "Content-Type: application/json" \
     -d '{"rating": 4, "comment": "El libro es bueno pero algunos capítulos podrían ser más detallados", "productId": 2, "userId": 5}'

echo "Datos creados exitosamente."