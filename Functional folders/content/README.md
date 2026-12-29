# Esquema editorial y propiedad del contenido

Todos los artículos publicados deben tener un registro JSON en `Functional folders/content/posts/<slug>.json`, una entrada en `Functional folders/content/posts.json` y una página generada en `Articles/<slug>/index.html`. El build publica estas páginas bajo `noticias/<slug>/index.html`.

## Plantilla editorial única

La única plantilla de presentación es `Functional folders/templates/article.html`. El importador y el proceso de publicación deben renderizar todos los artículos mediante ella. No se deben crear cabeceras, pies ni envoltorios editoriales alternativos dentro de cada artículo.

El orden fijo de bloques es:

1. Cabecera y navegación común.
2. Migas de pan y categoría.
3. Título.
4. Extracto o subtítulo.
5. Fecha y autor.
6. Imagen destacada (solo cuando no esté ya incluida en el cuerpo).
7. Cuerpo editorial, conservando párrafos, subtítulos, imágenes con pies, listas, citas, tablas y bloques especiales como clasificaciones.
8. Enlace para volver a las noticias.
9. Newsletter y pie común.

## Contrato de datos

Cada registro debe incluir: `id`, `slug`, `title`, `excerpt`, `date`, `modified`, `author`, `categories`, `content` y `featured_image`. Los artículos importados pueden añadir `source_id` y `featured_media_id`.

- `content` contiene únicamente el cuerpo editorial; no debe incluir el header, el footer ni el contenedor de artículo.
- Las imágenes se guardan en `Assets/posts/<id>/` y se publican mediante rutas bajo `assets/posts/`.
- No se debe duplicar la imagen destacada si el mismo adjunto ya aparece en el cuerpo.
- Las clasificaciones y resultados se conservan como bloques editoriales; no se convierten en tablas salvo que el contenido original ya lo sea.
- La sincronización con WordPress debe fusionar entradas; nunca debe eliminar del catálogo artículos manuales por importar solo los últimos posts.
- Antes de publicar, comprobar licencias de medios, conservar créditos y pies de foto.

## Validación

Ejecutar:

```bash
python -m py_compile "Functional folders/scripts/import_wordpress.py" "Functional folders/scripts/validate_native_content.py"
node --test "Functional folders/tests/native-content.test.mjs"
python "Functional folders/scripts/validate_native_content.py"
python "Functional folders/scripts/build_site.py"
python "Functional folders/scripts/validate_site_build.py"
```

El validador cubre todas las entradas del catálogo y comprueba que las páginas se han generado desde la plantilla compartida, que mantienen el orden de bloques y que los recursos locales existen.
