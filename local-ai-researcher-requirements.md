# Especificación de Requerimientos Técnicos: Investigador Autónomo de Papers de IA

Este documento detalla la arquitectura, componentes y fases de desarrollo para construir un repositorio de código abierto que implementa un agente de investigación autónomo. El sistema buscará, descargará, indexará y resumirá artículos científicos utilizando modelos locales y orquestación avanzada.

---

## 1. Visión General del Sistema
El objetivo es construir una aplicación completamente contenerizada mediante **Docker Compose** que actúe como un asistente de investigación científica. El usuario podrá solicitar resúmenes o análisis sobre temas de IA (ej. "agent orchestration", "local LLMs", "prompt engineering"), y el sistema recuperará de forma autónoma los papers más recientes de **ArXiv**, extraerá código relevante de **GitHub**, procesará la información localmente usando **LangChain** y **Ollama**, y mantendrá trazabilidad completa con **LangSmith**.

---

## 2. Arquitectura de Infraestructura (Docker-First)
El sistema debe desplegarse con un único comando: `docker-compose up --build`. Se requiere la orquestación de 4 servicios principales:

```
[ Frontend: Streamlit/Chainlit ]
               │
               ▼
   [ Backend: FastAPI + LangChain ] ───► [ Observabilidad: LangSmith (Cloud) ]
        │               │
        ▼               ▼
 [ LLM/Embeddings: Ollama ] ◄───► [ Vector DB: Qdrant / Chroma ]
```

### Servicios en `docker-compose.yml`:
1. **`ollama`**:
   - Imagen oficial de Ollama.
   - Configuración para persistir modelos en un volumen local (`./ollama_data`).
   - Script de inicialización automatizado (`entrypoint`) para descargar los modelos requeridos de forma nativa al levantar el contenedor:
     - LLM de Razonamiento/Agente: `llama3:8b` o `mistral:7b`.
     - Modelo de Embeddings: `nomic-embed-text`.
2. **`vector-db` (Qdrant o ChromaDB)**:
   - Base de datos vectorial persistente y ligera.
   - Exponer puertos necesarios para la comunicación interna con el backend.
3. **`backend`**:
   - Entorno Python 3.11+.
   - Instalación de dependencias: `langchain`, `langchain-community`, `langsmith`, `fastapi`, `uvicorn`, `pypdf`, `arxiv`, `requests`.
   - Variables de entorno compartidas para la conexión con Ollama, Vector DB y credenciales de LangSmith.
4. **`frontend`**:
   - Interfaz de usuario interactiva construida en **Streamlit** o **Chainlit**.
   - Comunicación directa con el backend mediante una API REST o WebSockets.

---

## 3. Módulos Técnicos y Requerimientos de Software

### Módulo A: Herramientas de Extracción Externa (Tooling)
El agente debe tener acceso a las siguientes herramientas integradas mediante LangChain (`@tool`):
1. **ArXiv Search Tool**:
   - Utilizar el SDK de `arxiv` en Python.
   - Debe recibir un término de búsqueda, ordenar por fecha de publicación reciente y retornar los metadatos básicos (Título, Autores, Resumen) junto con el URL del PDF.
2. **PDF Downloader & Parser**:
   - Descargar el PDF temporalmente en memoria o en un volumen compartido.
   - Procesar el documento utilizando un lector robusto (ej. `PyPDFLoader`).
   - **Estrategia de Chunking Académico**: Dado que los papers de ArXiv suelen tener doble columna y secciones densas, el `RecursiveCharacterTextSplitter` debe configurarse con un `chunk_size` de ~1000 tokens y un `chunk_overlap` de ~200 tokens, utilizando separadores lógicos (`

`, `
`, `.`).
3. **GitHub Scraper Tool (Opcional/Avanzado)**:
   - Si el paper menciona un repositorio de GitHub, extraer la URL y utilizar la API pública de GitHub para obtener el archivo `README.md` del código fuente oficial, aportando contexto práctico sobre la implementación.

### Módulo B: Lógica de Orquestación y Agente (LangChain)
1. **El Agente Autónomo (ReACT / Tool Calling)**:
   - Utilizar la arquitectura de agentes de LangChain con soporte para *Tool Calling*.
   - El *System Prompt* debe instruir al agente a actuar como un investigador riguroso. Ante una duda, debe decidir de manera autónoma si necesita buscar en ArXiv o profundizar en el texto del paper descargado.
2. **Estrategia de Resumen en Ventana Limitada (Map-Reduce)**:
   - Los modelos locales de 7B/8B tienen limitaciones de contexto prácticas (habitualmente entre 4k y 8k tokens estables). Un paper completo excede este límite.
   - Implementar una cadena de tipo **Map-Reduce** en LangChain:
     - **Map**: Resumir fragmentos individuales o secciones clave del paper (Introducción, Metodología, Conclusiones) en paralelo utilizando el modelo local.
     - **Reduce**: Combinar todos los sub-resúmenes en un informe consolidado final estructurado.

### Módulo C: Almacenamiento Vectorial (RAG Dinámico)
1. **Indexación en Caliente**:
   - Cada vez que el agente descarga un paper relevante, los fragmentos procesados de ese documento específico deben vectorizarse utilizando `nomic-embed-text` e inyectarse en una colección temporal en la Vector DB.
2. **Búsqueda Semántica de Soporte**:
   - Cuando el usuario haga preguntas específicas sobre detalles matemáticos o arquitectónicos del paper, el agente debe consultar esta colección vectorial para extraer los párrafos exactos y formular la respuesta basada en hechos, evitando la alucinación.

### Módulo D: Observabilidad y Trazabilidad (LangSmith)
1. **Configuración Nativa**:
   - El código debe inicializar el rastreo de LangSmith simplemente detectando las variables de entorno:
     ```env
     LANGCHAIN_TRACING_V2=true
     LANGCHAIN_ENDPOINT="https://api.smith.langchain.com"
     LANGCHAIN_API_KEY="tu_api_key_aqui"
     LANGCHAIN_PROJECT="local-ai-researcher"
     ```
2. **Validación de Trazas**:
   - Se debe evidenciar en LangSmith el flujo completo: desde el query del usuario, la ejecución de la herramienta de ArXiv, los pasos intermedios de razonamiento (*LLM Chain*), el proceso de Map-Reduce, hasta la respuesta final.

---

## 4. Plan de Ejecución para el IDE (Prompt de Desarrollo Paso a Paso)

Pasa las siguientes instrucciones secuenciales a tu asistente de codificación (IDE):

1. **Fase 1: Infraestructura Base** -> Escribe el archivo `docker-compose.yml` y los `Dockerfile` para el backend y frontend. Configura el servicio de Ollama para que descargue automáticamente `llama3` y `nomic-embed-text` en el arranque mediante un script de bash (`entrypoint.sh`).
2. **Fase 2: Conectores y Herramientas** -> Desarrolla un archivo `tools.py` en el backend. Implementa la función de búsqueda en ArXiv y el procesador de PDFs utilizando LangChain. Asegúrate de manejar errores si un PDF está corrupto o bloqueado.
3. **Fase 3: Core del Agente y Prompts** -> Crea el archivo `agent.py`. Configura el modelo local de Ollama usando `ChatOllama`. Define el prompt del sistema y ensambla el agente utilizando `create_tool_calling_agent` o la estructura de `LangGraph` si se prefiere un flujo cíclico más estricto. Implementa la lógica Map-Reduce para resúmenes extensos.
4. **Fase 4: API y Almacenamiento Vectorial** -> Conecta el agente con FastAPI en un archivo `main.py`. Configura la persistencia de embeddings en la base de datos vectorial seleccionada. Crea endpoints para recibir preguntas y retornar respuestas en streaming.
5. **Fase 5: Interfaz de Usuario y Pulido** -> Desarrolla el frontend en Streamlit que consuma los endpoints del backend. Añade un panel lateral para configurar las variables de entorno de LangSmith y visualizar el estado de la descarga de los documentos.
