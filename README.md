# Quiz de Área Bajo/Entre Curvas

Proyecto universitario de **Cálculo Integral** (2° semestre, Ingeniería en Sistemas): un quiz interactivo de opción múltiple sobre **área bajo una curva** y **área entre curvas** (eje X y eje Y), en vez de una calculadora libre. Se enfoca en un solo tema de la materia, con niveles de dificultad, gráfica interactiva por pregunta y explicación paso a paso (antiderivada + evaluación en los límites) al responder.

## Características Principales

*   **Banco de ejercicios curado:** las funciones y límites de cada pregunta están fijados a mano (no se generan al azar); lo aleatorio es qué preguntas del banco salen en cada partida y el orden de las opciones.
*   **Niveles de dificultad:** Fácil (área bajo una curva), Medio (área entre dos curvas), Difícil (varias regiones / eje Y), Mixto, y un bonus de teoría (técnicas de integración).
*   **Motor de integración simbólica real:** cada respuesta correcta y su procedimiento se calculan con SymPy (antiderivada exacta y evaluación en los límites, $F(b)-F(a)$), verificados numéricamente con SciPy (`quad`).
*   **Distractores basados en errores típicos:** las opciones incorrectas simulan errores reales de estudiante (olvidar la partición por lóbulos, invertir qué función va arriba, invertir los límites de integración).
*   **Gráfica interactiva con Plotly.js:** cada pregunta muestra las curvas involucradas; al responder se revela la región sombreada y los puntos de intersección.
*   **Explicación paso a paso:** planteamiento de la integral, antiderivada, evaluación F(b) − F(a), y resultado final, renderizado con MathJax.

---

## 1. Guía de Ejecución en Entorno Local

Sigue estos pasos para arrancar el servidor en tu computadora de desarrollo:

### Prerrequisitos
Tener instalado **Python 3.8 o superior**.

### Paso 1: Clonar o posicionarse en la carpeta del proyecto
Abre una terminal y colócate en el directorio raíz del proyecto:
```bash
cd "proyecto calculo"
```

### Paso 2: Crear e iniciar un entorno virtual (Virtual Environment)
Es una buena práctica para no saturar las librerías globales de tu sistema.

*   **En Windows (PowerShell):**
    ```powershell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    ```
*   **En macOS/Linux (Bash):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

### Paso 3: Instalar las dependencias
Instala todas las librerías necesarias especificadas en el archivo `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Paso 4: Iniciar la aplicación Flask
Ejecuta el servidor local de desarrollo:
```bash
python app.py
```

Abre tu navegador e ingresa a [http://localhost:5000](http://localhost:5000) para ver la aplicación web en acción.

---

## 2. Despliegue en Railway (PaaS)

Railway es excelente para desplegar aplicaciones web de manera rápida directamente desde GitHub.

1.  Crea un repositorio en GitHub y sube los archivos de este proyecto.
2.  Inicia sesión en [Railway.app](https://railway.app/).
3.  Crea un **New Project** y selecciona **Deploy from GitHub repo**.
4.  Elige tu repositorio del proyecto.
5.  Railway detectará automáticamente el archivo `Procfile` y la configuración de Python en `requirements.txt`.
6.  ¡Listo! Railway te proveerá de un dominio HTTPS público en pocos minutos.

---

## 3. Despliegue en VPS (Ubuntu + Gunicorn + Nginx + SSL)

Para un despliegue profesional e independiente en un servidor virtual privado (VPS) con sistema operativo Ubuntu, sigue este procedimiento estándar de la industria:

### Paso A: Preparación del VPS e instalación de paquetes base
Actualiza el sistema e instala las librerías necesarias:
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip python3-venv nginx git -y
```

### Paso B: Clonar el proyecto y preparar el entorno
Clona tu repositorio dentro de la carpeta `/var/www/` y crea el entorno virtual:
```bash
cd /var/www
sudo git clone <URL_DE_TU_REPOSITORIO> proyecto_calculo
cd proyecto_calculo
sudo python3 -m venv venv
source venv/bin/activate
sudo pip install -r requirements.txt
```
*(Asegúrate de dar permisos a tu usuario sobre este directorio si es necesario).*

### Paso C: Configuración de Gunicorn con Systemd
Crearemos un servicio en segundo plano (daemon) para que Flask corra continuamente mediante Gunicorn.

Crea el archivo de servicio:
```bash
sudo nano /etc/systemd/system/calculo.service
```

Pega el siguiente contenido (ajusta las rutas si tu usuario es diferente):
```ini
[Unit]
Description=Servidor Gunicorn para la App de Calculo
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/proyecto_calculo
ExecStart=/var/www/proyecto_calculo/venv/bin/gunicorn --workers 3 --bind unix:calculo.sock app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Guarda y cierra (`Ctrl+O`, `Enter`, `Ctrl+X`). Luego, activa e inicia el servicio:
```bash
sudo systemctl daemon-reload
sudo systemctl start calculo
sudo systemctl enable calculo
```

Verifica que el socket `calculo.sock` se haya creado exitosamente:
```bash
sudo systemctl status calculo
```

### Paso D: Configurar Nginx como Proxy Inverso
Nginx recibirá las conexiones del exterior en el puerto 80 (HTTP) y las redirigirá internamente al socket de Gunicorn.

Crea un archivo de configuración para el sitio en Nginx:
```bash
sudo nano /etc/nginx/sites-available/calculo
```

Pega el siguiente bloque de configuración (reemplaza `tu_dominio.com` por tu dominio público o IP del VPS):
```nginx
server {
    listen 80;
    server_name tu_dominio.com www.tu_dominio.com;

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/proyecto_calculo/calculo.sock;
    }

    location /static/ {
        alias /var/www/proyecto_calculo/static/;
    }
}
```

Habilita la configuración enlazándola a `sites-enabled`:
```bash
sudo ln -s /etc/nginx/sites-available/calculo /etc/nginx/sites-enabled/
```

Prueba la sintaxis de Nginx y reinicia el servicio:
```bash
sudo nginx -t
sudo systemctl restart nginx
```

### Paso E: Configuración de Certificado SSL (HTTPS gratis con Let's Encrypt)
Instala Certbot y el plugin de Nginx para configurar HTTPS automáticamente:
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d tu_dominio.com -d www.tu_dominio.com
```
Sigue los pasos en pantalla. Certbot modificará la configuración de Nginx para redirigir todo el tráfico HTTP a HTTPS de manera segura y configurará la renovación automática del certificado.

---

## 4. Marco Teórico (Área Bajo/Entre Curvas)

Dadas dos funciones continuas $f(x)$ y $g(x)$ definidas en un intervalo cerrado $[a, b]$, el **área de la región** acotada entre ellas se define como la integral del valor absoluto de su diferencia:
$$A = \int_{a}^{b} |f(x) - g(x)| \, \mathrm{d}x$$

Si $f(x) \geq g(x)$ para todo $x \in [a, b]$, el integrando simplemente es $(f(x) - g(x))$. Si las curvas se cruzan, se determinan los puntos de intersección y el área se calcula como la suma de las áreas de cada sub-intervalo (uno por cada lóbulo). El área bajo una sola curva es el caso particular $g(x) = 0$. También se puede plantear integrando respecto a $y$ (eje Y) cuando es más conveniente: $A = \int_{c}^{d} |f(y) - g(y)| \, \mathrm{d}y$.

Cada pregunta del quiz resuelve esta integral con la antiderivada exacta de SymPy, evaluándola en los límites ($F(b) - F(a)$), y verifica el resultado numéricamente con `scipy.integrate.quad`.

## 5. Banco de Preguntas

Las preguntas **no se generan al azar**: las funciones y límites de cada ejercicio están fijados a mano en [`quiz_bank.py`](quiz_bank.py) (listas `EXERCISES_FACIL`, `EXERCISES_MEDIO`, `EXERCISES_DIFICIL`) y las preguntas de teoría en `BONUS_QUESTIONS`. Lo aleatorio en cada partida es solamente qué preguntas del banco salen y en qué orden se muestran las opciones.

El archivo `quiz_bank.json` (el banco ya resuelto, con la respuesta correcta y el procedimiento paso a paso de cada ejercicio) se genera con:

```bash
python scripts/build_quiz_bank.py
```

Ejecuta este script cada vez que agregues o modifiques un ejercicio en `quiz_bank.py`. El script usa el motor de [`engine.py`](engine.py) para resolver cada ejercicio y `quiz_bank.generate_distractors()` para crear las 3 opciones incorrectas, simulando errores típicos de estudiante (olvidar la partición por lóbulos, invertir qué función va arriba, invertir los límites de integración).
