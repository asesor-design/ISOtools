---
codigo: EST-SGC-DOC-PRO-001
titulo: Procedimiento de control de información documentada
version: 1.5
fecha: 
firma_fecha: 
firma_version: 
firma_drive: 
drive: 1MzOCA0hZYhpyYd-irwU5fuNatontwi6i
formato: docx
dueno: Gestión y Control
padre: EST-SGC-MAN-001
relacion: Desarrolla
revision: Cada 2 años
resumen: Cómo se codifica, elabora, aprueba, publica, cambia y retira cada documento del SGC (cláusula 7.5). Es la regla que este gestor documental aplica.
---

# Procedimiento de control de información documentada

## Objetivo

Establecer los lineamientos para la elaboración, revisión, aprobación, distribución, actualización y disposición final de los documentos y registros del Sistema de Gestión de Calidad (SGC), asegurando que la información documentada esté identificada, disponible, protegida y vigente, conforme a la cláusula 7.5 de ISO 9001.

## Alcance

Aplica a toda política, manual, procedimiento, instructivo, formato, matriz y registro del SGC de STARTEC S.A., cualquiera sea su macroproceso o código.

## Responsables

- **Gestión y Control:** mantener el listado maestro de documentos, asignar códigos, controlar versiones, distribuir documentos vigentes y retirar copias obsoletas.
- **Gerente General:** revisar y aprobar todos los documentos del sistema y sus cambios.
- **Jefa de Operaciones / Contabilidad:** elaborar el contenido técnico del documento de su proceso, con el apoyo de Gestión y Control para la forma y codificación.
- **Todo el personal:** utilizar únicamente la versión vigente disponible en el repositorio controlado.

## Documentos de referencia

- EST-SGC-POL-001: Política de Calidad.
- EST-SGC-MAN-001: Manual del Sistema de Gestión de Calidad.

## Descripción del procedimiento

### 5.1 Codificación

Todo documento se identifica con la estructura MACROPROCESO-PROCESO-TIPO-SECUENCIAL (por ejemplo, MIS-OPS-EJE-PRO-001). Los tipos válidos son: POL (política), MAN (manual), PRO (procedimiento), INS (instructivo), MAT (matriz), REG (registro) y FOR (formato).

### 5.2 Elaboración y revisión

El dueño del proceso, con el apoyo de Gestión y Control, redacta el documento. Gestión y Control revisa que la forma, la codificación y las referencias cruzadas sean correctas antes de enviarlo a aprobación.

### 5.3 Aprobación

Gestión y Control (agente de cumplimiento) elabora los documentos con el dueño de cada proceso, y el **Gerente General los revisa y aprueba**: políticas, manuales, procedimientos, instructivos y matrices. Los formatos y registros se aprueban junto con el documento que los origina. La aprobación queda con la firma del Gerente General en la versión vigente (matriz completa en EST-SGC-INT-MAT-001).

Un documento sin fecha de aprobación es un borrador: no se aplica ni se audita hasta tenerla.

**Registro de la firma.** Las políticas, manuales, procedimientos, instructivos y matrices se aprueban con la firma de quien corresponde en la copia impresa. Una vez firmada:

1. Se escanea en PDF y se sube a la carpeta iso de Drive, en la subcarpeta del documento, con el nombre `CÓDIGO_vVERSIÓN_firmado.pdf`.
2. En el encabezado del documento se completan `fecha` (fecha de aprobación), `firma_fecha` (fecha de la firma), `firma_version` (la versión firmada) y `firma_drive` (el ID del PDF en Drive).
3. ISOtools muestra entonces 🟢 Firmado en el árbol, en la ficha y en el Listado maestro, con el botón «Ver copia firmada».

La firma vale solo para la versión firmada. Si el documento cambia de versión, ISOtools lo marca 🟠 «Firma de versión anterior» hasta que se firme la nueva. Los formatos y registros (⚪) no se firman como documento: se firman cada vez que se llenan.

### 5.4 Publicación y distribución

Solo existe un repositorio controlado, administrado por Gestión y Control: la carpeta **iso** de Google Drive para los originales aprobados y **ISOtools** para su consulta. Toda copia impresa se considera automáticamente "no controlada" y pierde validez frente a la versión digital vigente.

### 5.5 Control de cambios

Toda modificación se registra en la sección «Bitácora de cambios» del propio documento antes de publicar la nueva versión, indicando sección modificada, descripción del cambio y fecha.

### 5.6 Revisión periódica

Las políticas y manuales (tipo POL/MAN) declaran su propia frecuencia en la sección "Frecuencia de revisión" de cada documento. Los procedimientos, instructivos, matrices, registros y formatos (tipo PRO/INS/MAT/REG/FOR) no incluyen esa sección: se revisan por defecto cada 2 años, o antes si cambia el proceso que documentan, la normativa aplicable, la estructura organizacional, o los resultados de una auditoría interna lo justifican.

### 5.7 Registros en sistemas digitales

Los registros que se generan en sistemas (Iristrace, ISOtools, Google Drive, sistema contable) se controlan igual que los demás: cada registro declara su sistema de soporte, y cada sistema tiene dueño, usuarios individuales y respaldo mensual fuera de la plataforma, según EST-SGC-INT-MAT-001.

### 5.8 Disposición de versiones obsoletas

Las versiones reemplazadas se retiran de circulación y se archivan por Gestión y Control marcadas como "DOCUMENTO OBSOLETO – SOLO REFERENCIA HISTÓRICA".

## Matriz de riesgos y controles asociados

| Riesgo identificado | Nivel | Control aplicado | Ejecutor |
|---|---|---|---|
| Uso de versiones obsoletas o copias no controladas | MEDIO | Repositorio único controlado; retiro inmediato de versiones reemplazadas; codificación y numeración ISO 9001. | Gestión y Control |

## Indicadores de gestión

- **Cumplimiento del calendario de revisión:** (Documentos revisados dentro de su plazo / Total de documentos vigentes) × 100. Meta: ≥ 95%.

## Registros generados

| Código del registro | Nombre del registro | Responsable del archivo | Retención |
|---|---|---|---|
| EST-SGC-DOC-REG-001 | Listado maestro de documentos del SGC | Gestión y Control | Permanente |

## Bitácora de cambios

| Versión | Sección | Descripción del cambio | Fecha |
|---|---|---|---|
| 1.2 | 5.3, 5.4, 5.6, 5.7 | Aprobación por tipo de documento, repositorio real y registros en sistemas digitales. | 30/11/2026 |
| 1.3 | 5.3 | Registro de la firma de los documentos y su indicador en ISOtools. | 30/11/2026 |
| 1.4 | 5.3 | El agente de cumplimiento revisa los documentos antes de su aprobación. | 01/12/2026 |
| 1.5 | Responsabilidades; Aprobación | El Gerente General revisa y aprueba todos los documentos del sistema; el Representante Legal no interviene en las aprobaciones. | 06/12/2026 |
