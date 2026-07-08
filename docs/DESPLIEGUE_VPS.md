# Guía de despliegue — Quiz de Área Bajo/Entre Curvas

Guía para subir el proyecto a GitHub y desplegarlo en tu VPS (`31.220.99.243`) con **Easypanel**.

El repositorio ya está inicializado y con el primer commit hecho (rama `main`). Solo faltan tus pasos con tus credenciales.

---

## 1. Crear el repositorio en GitHub

1. Entra a https://github.com/new (cuenta **JostinRendonL**).
2. Nombre sugerido: `quiz-calculo-integral`.
3. Déjalo **vacío** (sin README, sin .gitignore — este proyecto ya los trae).
4. Crea el repo.

## 2. Subir el código (desde la carpeta del proyecto)

Abre una terminal en `C:\Users\Home\Desktop\proyecto calculo` y ejecuta:

```bash
git remote add origin https://github.com/JostinRendonL/quiz-calculo-integral.git
git push -u origin main
```

> Si te pide usuario/contraseña, usa tu **token personal** de GitHub (no la contraseña normal).

## 3. Desplegar en Easypanel

1. Entra a tu Easypanel (en `31.220.99.243`).
2. **Create → App**.
3. En **Source**, elige **GitHub** y selecciona el repo `quiz-calculo-integral`, rama `main`.
4. En **Build**, elige **Dockerfile** (el proyecto ya incluye uno). Easypanel lo detecta solo.
5. En **Environment / Port**: el contenedor expone el puerto **5000**. En Easypanel, en la sección de **Domains / Proxy**, apunta el dominio al puerto **5000** del contenedor.
6. (Opcional) Asigna un subdominio, por ejemplo `calculo.dentaklin.shop`, y activa HTTPS (Let's Encrypt) desde Easypanel.
7. **Deploy**.

En 1–3 minutos la app queda en línea. El link que le pasas a tus compañeros es ese subdominio (funciona igual en celular).

## 4. Actualizar la app más adelante

Cada vez que cambies algo:

```bash
git add -A
git commit -m "descripción del cambio"
git push
```

Easypanel puede redeployar automáticamente al detectar el push (o le das **Deploy** manual).

---

## Notas técnicas

- **No hace falta `.env`**: la app ya no usa APIs externas ni claves. El `.env` viejo está en `.gitignore` y **no se sube**.
- **Banco de preguntas**: `quiz_bank.json` va incluido, y además el `Dockerfile` lo regenera al construir la imagen (`python scripts/build_quiz_bank.py`), así que nunca falta.
- **Servidor de producción**: `gunicorn app:app` con 2 workers (definido en el `Dockerfile` y el `Procfile`).
- **Puerto**: el contenedor escucha en `PORT` (por defecto 5000).

### Alternativa sin Docker (Nixpacks)

Si prefieres que Easypanel use Nixpacks en vez del Dockerfile, funciona igual: detecta Python por `requirements.txt` y arranca con el `Procfile` (`web: gunicorn app:app --bind 0.0.0.0:$PORT`).
