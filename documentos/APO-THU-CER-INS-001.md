---
codigo: APO-THU-CER-INS-001
titulo: Instructivo de control de certificados (ISOtools)
version: 2.2
fecha: 01/09/2026
firma_fecha: 
firma_version: 
firma_drive: 
drive: 1faquucN4VVVMXvrfuOMZMv8ZkD5giA_C
formato: docx
dueno: Gestión y Control
padre: APO-THU-MAN-001
relacion: Deriva
revision: Cada 2 años
resumen: Cómo registrar personas, marcar sus documentos exigibles, cargar certificados en ISOtools y leer el semáforo de vencimientos.
---

# Instructivo de control de certificados (ISOtools)

## Objetivo

Establecer las directrices paso a paso para el control, almacenamiento y monitoreo de los certificados de competencias y habilitaciones (trabajo en alturas, riesgo eléctrico, certificados médicos, entre otros) tanto de colaboradores directos de STARTEC S.A. como de terceros (contratistas), mediante el uso del Sistema Automatizado de Gestión de Datos basado en Streamlit.

## Alcance

Este instructivo es de aplicación obligatoria para el ingreso, validación y seguimiento de toda la documentación habilitante requerida para autorizar a colaboradores y personal externo a ejecutar trabajos operativos o administrativos de riesgo dentro de las instalaciones o proyectos de STARTEC S.A.

## Responsables

- **Gestión y Control:** administrar ISOtools, cargar y validar la autenticidad de los certificados, y gestionar los accesos a la app y a Drive.
- **Jefa de Operaciones y Supervisores de campo:** asegurar que ningún colaborador o contratista inicie labores sin que sus certificados figuren en estado «Vigente» en ISOtools.
- **Terceros (contratistas y proveedores):** proveer la documentación habilitante actualizada (física o digital) a su contraparte en STARTEC antes del inicio de cualquier obra o servicio.

## Herramientas y sistemas

- **Plataforma:** ISOtools, sección **Personal habilitado** (páginas Panel de control, Cargar certificados y Equipo).
- **Datos:** hoja de Google «Registros» (documentos), «Colaboradores» y «Supervisores».
- **Archivos:** Google Drive, una carpeta por persona identificada por su cédula. Los documentos de confiabilidad (antecedentes, Fiscalía, visita domiciliaria, declaración anual) van a la carpeta restringida (APO-THU-CRI-MAT-001).
- **Avisos:** correo automático cada día laborable a las 07:00 a cada supervisor y a Gestión y Control.

## Instrucciones del proceso

### 5.1 Acceso

1. Abrir ISOtools e ingresar la contraseña de la app. La sesión se mantiene 12 horas en ese navegador.
2. En el menú lateral, entrar a **Personal habilitado**.

### 5.2 Registrar a una persona (página Equipo)

1. Pestaña **Colaboradores** ▸ nueva ficha: cédula, nombre, cargo, supervisor y estado (activo o inactivo). Para personal de un tercero se registra igual, indicando su empresa en el cargo.
2. Marcar los **documentos exigibles** de esa persona según su tarea y su nivel de criticidad (APO-THU-GDR-MAT-001 y APO-THU-CRI-MAT-001). Antecedentes penales y Fiscalía se exigen a todos.
3. Si trabaja para un cliente con renovación anual (etiqueta Diebold), marcar la etiqueta en **Etiquetas y equipos**.

### 5.3 Cargar certificados (página Cargar certificados)

1. Elegir el modo: **Un documento**, **Varios de una persona** o **Uno que cubre a varias personas** (planilla del IESS y similares).
2. Elegir a la persona, el tipo de documento (el sistema lo propone por el nombre del archivo) y la **fecha de emisión**. La fecha de caducidad la calcula el sistema según el tipo; solo el tipo «Otros» pide la fecha a mano.
3. Adjuntar el archivo (PDF o imagen) y guardar. Si ya había uno vigente del mismo tipo, el anterior pasa al historial.
4. **Planilla del IESS (cada mes):** en «Uno que cubre a varias personas», con tipo *Afiliación IESS* y la fecha de emisión del comprobante, pulsar **Marcar a las personas que aparecen en el PDF**. La app marca a los colaboradores activos que figuran en la planilla y lista quién falta, quién no tiene ficha y quién está inactivo. La planilla vence el **día 15 del mes siguiente** a su emisión (emitida el 04-11-2026 → vence el 15-12-2026).

### 5.4 Consultar y abrir certificados (página Panel de control)

- **Vencimientos:** tabla filtrable por estado, tipo, supervisor y etiqueta. Debajo, **Ver archivo** muestra el PDF dentro de la app, sin necesitar permisos en Drive.
- **Cumplimiento:** qué le falta a cada persona según sus documentos exigibles.
- **Expediente:** ficha de una persona con todos sus documentos e historial.
- **Auditoría:** bitácora de cambios hechos en el sistema.

### 5.5 Estados del semáforo

| Estado | Significado | Qué hacer |
|---|---|---|
| 🟢 VIGENTE | Más de 30 días de validez. | La persona puede ser asignada. |
| 🟡 POR RENOVAR | Vence en 30 días o menos. | Pedir la renovación; llegan avisos a los 30, 15, 7 y 1 día. |
| 🟠 RENOVAR POR ETIQUETA | Vigente por ley, pero el cliente con etiqueta exige renovarlo al año. | No asignar a ese cliente hasta renovar. |
| 🔴 VENCIDO | Caducado. | Prohibido asignar tareas que lo requieran hasta cargar uno vigente. |
| ⬛ NO CARGADO | Exigible y nunca cargado. | Igual que vencido. |

El sistema **no bloquea** asignaciones: las asignaciones se hacen en Iristrace. El control lo ejecuta la Jefa de Operaciones al asignar (MIS-OPS-EJE-PRO-001, 5.2) y el Supervisor de campo en el checklist previo (MIS-OPS-CHK-FOR-001).

## Matriz de riesgos y controles asociados

| Riesgo identificado | Nivel | Control aplicado | Ejecutor |
|---|---|---|---|
| Accidente o servicio mal ejecutado por personal propio o de terceros sin certificación vigente | ALTO | Semáforo y correos automáticos de vencimiento; verificación en ISOtools antes de asignar y en el checklist previo. | Jefa de Operaciones |
| Pérdida o filtración de certificados y datos personales | MEDIO | Archivos en Drive con la cuenta de la app; documentos de confiabilidad en carpeta restringida; historial de versiones. | Gestión y Control |

## Indicadores de gestión

- **Cumplimiento documental:** (Personas activas con todos sus documentos exigibles vigentes / Total de personas activas) × 100. Meta: 100%. Lo calcula el Panel de control.
- **Terceros habilitados:** (Personal de terceros con documentos vigentes / Total de personal de terceros activo) × 100. Meta: 100%.

## Registros generados

| Código del registro | Nombre del registro | Responsable del archivo | Soporte | Retención |
|---|---|---|---|---|
| APO-THU-CER-REG-001 | Base de datos de personal y estado de certificados | Gestión y Control | Hoja de Google vinculada a ISOtools | Permanente (histórico) |
| APO-THU-CER-REG-002 | Repositorio de certificados (PDF) | Gestión y Control | Google Drive (carpeta por persona) | Vigencia + 3 años |

## Bitácora de cambios

| Versión | Sección | Descripción del cambio | Fecha |
|---|---|---|---|
| 2.0 | Todas | Reescrito según el funcionamiento real de ISOtools: sin «Nuevo Registro» ni usuario individual, caducidad calculada por el sistema, estados reales del semáforo y aclaración de que el sistema no bloquea asignaciones. Pendiente de aprobación. | 30/11/2026 |
| 2.1 | Registros generados | Se separa el responsable del archivo (Gestión y Control) del soporte. | 05/12/2026 |
| 2.2 | 5.3 Cargar certificados | Carga mensual de la planilla del IESS: lectura de cédulas del PDF y vigencia hasta el día 15 del mes siguiente a la emisión. | 06/12/2026 |
