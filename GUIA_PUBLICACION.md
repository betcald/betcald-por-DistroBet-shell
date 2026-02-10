# Guía de Empaquetado y Publicación

Este documento explica cómo construir, utilizar y publicar la aplicación DistroBet-shell.

## Construcción del AppImage

Para generar un nuevo AppImage (por ejemplo, después de actualizar el código), ejecuta el siguiente comando desde la raíz del proyecto:

```bash
./venv/bin/python packaging/build.py
```

El proceso:
1.  Verificará e instalará `pyinstaller` si es necesario.
2.  Compilará la aplicación Python.
3.  Descargará `appimagetool`.
4.  Generará el archivo `DistroBet-shell-x86_64.AppImage`.

## Cómo Usar el AppImage

El archivo generado `DistroBet-shell-x86_64.AppImage` es un ejecutable autocontenido.

1.  Dale permisos de ejecución (si no los tiene):
    ```bash
    chmod +x DistroBet-shell-x86_64.AppImage
    ```

2.  Ejecútalo:
    ```bash
    ./DistroBet-shell-x86_64.AppImage
    ```

> [!NOTE]
> El AppImage requiere que `distrobox` y `podman` (o docker) estén instalados en tu sistema anfitrión.

## Publicación en GitHub

Si no tienes una cuenta de GitHub, necesitarás crear una gratuita en [github.com](https://github.com).

### 1. Preparación Local (Git)

Primero, inicializa el control de versiones en tu carpeta y configura qué archivos ignorar (para no subir basura).

1.  **Crear .gitignore**: Asegúrate de tener un archivo `.gitignore` con este contenido:
    ```text
    venv/
    __pycache__/
    build/
    dist/
    *.spec
    *.AppImage
    *.log
    .vscode/
    ```

2.  **Inicializar y confirmar**:
    ```bash
    git init
    git add .
    git commit -m "Versión inicial de DistroBet-shell"
    ```

### 2. Subir el Código

1.  Crea un **Nuevo Repositorio** en GitHub (sin README ni .gitignore, ya los tienes).
2.  Sigue las instrucciones que te da GitHub para "empujar un repositorio existente":
    ```bash
    git remote add origin https://github.com/TU_USUARIO/DistroBet-shell.git
    git branch -M main
    git push -u origin main
    ```

### 3. Publicar el AppImage (Releases)

**No subas el archivo .AppImage directamente al código.** GitHub tiene una sección especial para binarios llamada "Releases".

1.  En tu repositorio en GitHub, ve a la sección **Releases** (a la derecha).
2.  Haz clic en **Draft a new release**.
3.  Ponle una etiqueta (Tag v1.0.0) y un título.
4.  Arrastra tu archivo `DistroBet-shell-x86_64.AppImage` al cuadro de adjuntos.
5.  Haz clic en **Publish release**.

¡Ahora cualquiera podrá descargar tu aplicación desde ahí!
