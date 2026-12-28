# Instrucciones de desarrollo — El Farolillo Rojo

Estas instrucciones son obligatorias para cualquier asistente de IA o desarrollador que trabaje en este repositorio.

## Destinos fijos

- Repositorio: https://github.com/JuliFendezOrtiz/El_Farolillo_Rojo
- GitHub Project: https://github.com/users/JuliFendezOrtiz/projects/3
- Rama principal: `main`

No cambies de repositorio ni de Project salvo petición expresa del propietario.

## Antes de implementar

1. Lee la petición completa y determina el resultado esperado.
2. Inspecciona el código, arquitectura, convenciones, dependencias y pruebas relacionadas antes de proponer cambios.
3. Comprueba si la petición procede de una issue o si existe ya una issue abierta que cubra exactamente el trabajo.
4. Si el usuario pide crear una tarea, crea una issue en este repositorio y añádela al Project indicado. Verifica que el elemento aparece en el Project. Si las herramientas disponibles no permiten añadirlo, informa de la limitación; nunca afirmes que está añadido sin comprobarlo.
5. **No empieces a implementar sin una issue abierta asociada.** Si no existe, pide al usuario que facilite una o pregunta expresamente si desea que la crees.

## Flujo obligatorio de implementación

Para cada cambio solicitado:

1. Analiza la issue y sus criterios de aceptación; aclara internamente el alcance con el código existente y evita cambios ajenos.
2. Crea una rama dedicada y asociada a la issue a partir de `main`. Convención: `feature/<numero>-<slug>` o `fix/<numero>-<slug>`.
3. Implementa los cambios en esa rama. Mantén el alcance limitado a la issue.
4. Ejecuta las pruebas, validaciones, comprobaciones de formato y build que correspondan. No declares verificaciones que no se hayan ejecutado.
5. Abre un pull request hacia `main`, explica los cambios y las comprobaciones realizadas, e incluye una referencia a la issue (por ejemplo, `Refs #123`).
6. Revisa el resultado y los checks disponibles. Cuando sea posible y no haya bloqueos, mergea el pull request.
7. Comunica los enlaces de issue y PR, el resumen, las pruebas ejecutadas y el resultado del merge.

## Estado de las issues: control exclusivo del usuario

- **Nunca cierres una issue ni cambies su estado a Done.**
- No uses en los PR expresiones automáticas como `Closes #123`, `Fixes #123` o `Resolves #123`, porque cerrarían la issue al mergear.
- Usa referencias no vinculantes como `Refs #123` o `Related to #123`.
- Después del merge, deja la issue abierta y en su estado actual. El propietario actualizará manualmente el Project y sus estados.

## Reglas de calidad

- No inventes requisitos ni datos. Si falta contexto esencial, pregunta antes de implementar.
- Respeta la arquitectura, estilo, accesibilidad, rendimiento y compatibilidad existentes.
- No introduzcas secretos, credenciales ni datos personales en el repositorio.
- No hagas commits directamente sobre `main`.
- No trabajes sin issue, sin rama o sin pull request.
- No marques como completada una tarea solo porque el PR se haya mergeado.
- Si una operación no está disponible por permisos o por limitaciones de las herramientas, explica exactamente qué quedó pendiente; no simules haberla realizado.
