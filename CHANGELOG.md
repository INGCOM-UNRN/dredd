# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/);
versiones según [SemVer](https://semver.org/lang/es/).

## [2027-A.0] - 2026-12-02

### Agregado

- **cohorte**: calcular tasa de aprobación y desglose por herramienta (`07bcc37`)
- **java,tests**: soportar gradlew/mvn test en AdaptadorJava y Oráculo 5 (`eb743a6`)
- **similitud**: integrar motor JPlag y soporte multilenguaje en análisis (`4f6300d`)
- **lenguajes**: agregar adaptadores para C, Python y Java (R7) (`5b886d9`)
- **moodle**: paquete para el calificador desde las notas de deckard (Ola 46) (`89357db`)
- **similitud**: cruzar Winnowing con el AST de weyl en toda la cohorte (`82a9ff7`)
- **config**: casos_catedra: false para actividades sin casos por decisión (Ola 32) (`3095345`)
- **funciones**: casos con driver también en makefiles individuales (Ola 32) (`8fa61df`)
- **banco**: banco por tema, mapeo de ids y casos de funciones con driver (Ola 32) (`9d69210`)
- **targets**: targets del docente con dredd.mk en la corrección (Ola 30) (`cf60b49`)
- **cohorte**: índice de error por concepto e informe anónimo de qué reforzar (Ola 26) (`40c3c54`)
- **cohorte**: planilla de seguimiento de una cohorte de Classroom (Ola 25) (`5198b90`)
- **motoko**: en las actividades de TDAs, el encapsulamiento entra al informe y a la nota (Ola 17) (`737045e`)
- **config show**: mostrar el banco de deckard declarado (`c50f516`)
- **deckard sync**: empaquetar desde el banco los ejercicios de una guía (`bb4f258`)
- **fuzz-gen**: aceptar el id de un ejercicio del banco de deckard como modelo (`ef53c0d`)
- **guias**: completar ejercicios desde el banco de deckard y avisar los que no tienen casos (`30b44aa`)
- **cluster-errors**: agrupar la cohorte por similitud estructural con weyl (`e90cd19`)
- **eval**: cursor de corridas masivas en auditoria.json con --resume y --failed-only (`4a5148e`)
- **devolucion**: hallazgos comunes con enlaces al apunte, cluster-errors por cohorte y registro de auditoría de versiones (QoL #331) (`b084190`)

### Cambiado

- **export-report**: leer el Markdown con markdown-it-py (`a363da4`)
- **informes**: partir write_individual_tool_reports en un informe por herramienta (390 → 77 líneas) (`227a3e6`)
- **cli**: fuzz-gen y audit-makefile avisan que pasan a drake y wierzbowski (`7e3f045`)
- **evaluacion**: partir run_ripley_analysis por etapa, con caracterización previa (N-ECO-16) (`414ed56`)
- **cli**: partir cli.py de 1.896 líneas en un paquete con un módulo por área (N-DREDD-04) (`16a6034`)
- **cli**: usar el TyperConErrores y los textos en español de yutani (N-ECO-14) (`01b91a1`)
- **compilacion**: dejar de usar esper, que se retiró (N-ESPER-01) (`dc6de1f`)

### Corregido

- **sandbox,tests**: omitir RLIMIT_AS si max_memory_mb=0 y aislar monkeypatch de which (`5b041c7`)
- **deps,mypy**: actualizar pines con yutani y corregir tipos de compilador/fuzzing (`f000514`)
- **mensajes**: unificar términos con el apunte en los textos docentes (Ola 43) (`0f1da54`)
- **informe**: no arrastrar secciones de una evaluación anterior (`993fff6`)
- **analisis**: sin los hallazgos de ripley sobre la biblioteca de la cátedra (`2c33fc0`)
- **analisis**: hallazgos de ripley y gaff vigentes, sin falsos positivos de espaciado y con rutas relativas (`340f99c`)
- **binarios**: informar sólo los binarios que el alumno entregó, no los de una compilación previa (`0555c28`)
- **config**: una regla de GitHub o sin zip_pattern no coincide con cualquier ZIP (`ec9943c`)
- **rutas**: un nombre de actividad resuelve primero al submissions_dir declarado (`d534e69`)
- **plagiarism**: umbral y boiler-strip según checks.plagiarism de dredd.yaml (`2b542f7`)
- **export**: salidas en el directorio de entregas y estado desde auditoria.json (`f0f1533`)
- **evaluate clean**: tipo del nombre del alumno sin None para mypy (`cd261f1`)
- **evaluate clean**: reconocer los artefactos de las entregas de GitHub (`7c4b4c8`)
- **eval**: los informes usan las plantillas de plantillas_dir de dredd.yaml (`5801351`)
- **tests**: pr-fix no hace push -f a GitHub durante los tests (`d2b3bb7`)
- **resumen**: los binarios no aparecen como archivos fuente en resumen.md (`556b853`)
- **pruebas**: make test por suite con el final de la salida y sin marcar la compilación como fallida (`e90ee06`)
- **deps**: actualizar pin de nostromo y lockfile (`5f9891e`)
- **fuzz-gen**: compilar con clang cuando con_libfuzzer esta activo y actualizar nostromo (`3c6402e`)
- **cli**: map sin entregas y eval-shielded fallido no terminan con 0 (N-ECO-18) (`2a555e9`)
- **cli**: una ruta de entrada que no existe es un error de uso (N-ECO-18) (`e887ee8`)
- **doctor**: marcar como falla una herramienta instalada que no arranca (N-DREDD-06) (`8a525a2`)

### Documentación

- **readme**: sincronizar referencia generada de comandos (`14d70fa`)
- **manual**: actualizar referencia de dredd a INGCOM-UNRN/dredd (`676bd16`)
- **readme**: actualizar información de contacto (`f27c116`)
- **readme**: regenerar la referencia de comandos desde ayuda de la CLI (`e4753b7`)
- **readme**: plantillas y banco de deckard desde dredd.yaml, deckard sync y umbral de plagio (`7b3afc4`)
- **readme**: códigos de salida y salida JSON en la referencia generada (N-ECO-09) (`e52f5be`)
- **manual**: instalar desde git y no desde la ruta local del docente (N-ECO-21) (`4320bef`)
- **readme**: referencia generada de requisitos por sistema y comandos (N-ECO-09) (`f562342`)

### Mantenimiento

- **r7**: condicionar hallazgos AST de python/java a disponibilidad de ripley-py/ripley-java (`3368c32`)
- **deps**: actualizar pin de yutani a 6e42d7ab (`f7d2718`)
- **pyproject**: configurar extras por lenguaje, entry-points y URLs de INGCOM-UNRN (`2fa522c`)
- **workflows**: actualizar setup-uv a v7 para soporte nativo de Node 24 (`a93fdc7`)
- **deps**: actualizar brotli y pillow en uv.lock por vulnerabilidades conocidas (`72ada49`)
- **mypy**: tipos del paquete sin errores y exigidos en el CI (`3f95a73`)
- **ruff**: reglas B (bugbear, sin B008) corregidas y exigidas en el CI (`c04dacc`)
- **informes**: caracterización de write_individual_tool_reports antes de partirla (`4a6da01`)
- **deps**: sube yutani a cf49348 (problemas de YAML en español) y alinea fijaciones (`a264cfe`)
- **deps**: subir yutani a 31f79c9 y las herramientas de las que depende (`1de473f`)
- **deps**: subir yutani a 4b99a42 y nostromo a 6469841 (N-ECO-14, N-NOSTROMO-01) (`2c4851c`)
- volver a sincronizar todos los extras ahora que deckard es público (`ffc063e`)
- sincronizar solo el extra ecosistema mientras deckard sea privado (`1671cb5`)
- **deps**: declarar daedalus, nostromo, gaff y spunkmeyer (extra ecosistema) y deckard (extra guias) como extras en lugar de importarlos de carpetas hermanas (N-ECO-01) (`34a0d0b`)

## [Sin publicar]

### Agregado

- **banco**: búsqueda en un banco organizado por tema (por el `id:` del ejercicio); `ejercicios_banco` en la regla de la actividad (y `banco:` en el ítem de la guía) para mapear ids de la práctica a los del banco; los ids genéricos (`ejercicioN`, `entrega_N`) sólo se resuelven así; `deckard sync` empaqueta con el id mapeado (Ola 32).
- **casos_catedra: false** en la regla de una actividad que se corrige sin casos de la cátedra por decisión: `config validate` lo informa sin avisar (Ola 32).
- **funciones**: casos de `tests/funciones/` (banco o `.ripkg`) que se corren compilando el archivo del alumno, con su `main` renombrado, junto al driver del ejercicio; cuentan como casos en `config validate` (Ola 32).
- **targets del docente**: `targets_docente` en la regla de la actividad (la carpeta de `deckard guide practica`): la evaluación copia `dredd.mk` y `.dredd/` en la entrega, corre cada `make dredd-…` en los ejercicios declarados, los suma al informe (sólo los visibles para el alumno) y a la nota de pruebas según su peso, y descarta e informa un `dredd.mk` o un target `dredd-…` propio de la entrega; `config validate` los verifica (Ola 30).
- **makefiles individuales**: dentro de `ejercicios/` vale cualquier nombre de carpeta (los ids del banco de las prácticas generadas), no sólo `ejercicioN` (Ola 30).
- **cohorte**: `dredd cohorte <carpeta>` arma la planilla de seguimiento de una cohorte de GitHub Classroom (un repo clonado por alumno): estado de cada entrega con el veredicto de perfil de ripley, observaciones más frecuentes con enlace al apunte y tiempos (commits del alumno, último commit y atraso respecto de `--fecha-limite`), en `cohorte.csv`, `cohorte.md` y `cohorte.json`. Lo usa sulaco `cohorte.yml` (Ola 25).
- **cohorte**: índice de error por concepto (porcentaje de entregas analizadas con observaciones del tema) en `cohorte.md` y en `conceptos.md`, un informe anónimo (sin nombres ni repos) para compartir con todo el equipo; con el cron semanal de sulaco `cohorte.yml` es el informe semanal de qué reforzar en clase. `cluster-errors` y `cohorte` comparten el cálculo (`cohorte.agrupar`) (Ola 26).

### Cambiado

- **export-report**: el Markdown se lee con `markdown-it-py` (CommonMark con tablas) en lugar del parser propio. Se conservan la negrita, el código y los enlaces en listas y párrafos (antes se perdían, incluidos los enlaces al apunte de «Para repasar»), las listas numeradas y `\|` dentro de una celda; las notas `> [!WARNING]` se muestran como recuadros y los comentarios `<!-- dredd-section … -->` ya no aparecen como texto. Sin HTML crudo: un `<script>` del informe sale como texto.

## [2.1.0] - 2026-09-28

Primera versión con registro de cambios; lo anterior está en el historial de git.

### Agregado

- **cli**: cumplir el contrato de línea de comandos de LINEAMIENTOS §3.2 (N-ECO-04) (`da50a96`)

### Corregido

- **cli**: mostrar los errores de uso como mensajes en lugar de tracebacks (N-ECO-05, N-DREDD-05) (`6fe758d`)
- **tipos**: importar los nombres de typing usados en anotaciones (N-ECO-08) (`45676d0`)
- **export**: evitar el bucle infinito de export-report con líneas que empiezan con # o | (N-DREDD-01) (`6f3ff03`)
- **sandbox**: no montar la raíz del disco al ejecutar entregas (N-DREDD-02) (`4aac96f`)

### Documentación

- incorporar manual de uso integral y referencia tecnica (dredd) (`b30e651`)

### Mantenimiento

- **calidad**: verificar errores de Python y dependencias vulnerables (N-ECO-08, N-ECO-13) (`65b5f11`)
- **deps**: mover las dependencias de desarrollo a dependency-groups (N-ECO-07) (`3741cdc`)
