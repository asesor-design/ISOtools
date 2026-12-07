---
codigo: MIS-OPS-IRI-INS-001
titulo: Instructivo de reporte y seguimiento de trabajos en Iristrace
version: 1.2
fecha: 
firma_fecha: 
firma_version: 
firma_drive: 
formato: docx
dueno: Jefa de Operaciones
padre: MIS-OPS-EJE-PRO-001
relacion: Desarrolla
revision: Cada 2 años
resumen: Cómo se registra en Iristrace cada trabajo con un cliente, desde la orden de trabajo hasta la conformidad firmada, la encuesta de satisfacción y el reporte al cliente; qué campos debe tener cada formulario y cómo se hace el seguimiento semanal.
---

# Instructivo de reporte y seguimiento de trabajos en Iristrace

## Objetivo

Que cada servicio prestado a un cliente quede registrado de principio a fin en un solo sistema, Iristrace, con la evidencia que exigen ISO 9001 (planificación, ejecución, liberación y satisfacción del cliente) y BASC (identificación del personal y control de herramientas y materiales en sitio).

## Alcance

Todos los servicios de mantenimiento preventivo y correctivo y de adecuaciones de interiores, ejecutados por personal propio o de terceros, desde que el cliente pide el trabajo hasta que se factura.

## Responsables

- **Jefa de Operaciones:** administra Iristrace (formularios, usuarios, plantillas de reporte), crea las órdenes de trabajo, revisa los trabajos abiertos cada semana y exporta los registros cada mes.
- **Supervisor de campo:** completa el checklist previo y el cierre en sitio, verifica la identidad y la habilitación del personal y obtiene la conformidad del cliente.
- **Técnicos de campo:** registran fotos, novedades y materiales durante el trabajo.
- **Contabilidad:** factura con el número de orden de trabajo de Iristrace.
- **Gestión y Control:** usa los datos de Iristrace para los indicadores y para las no conformidades.

## Recorrido de un trabajo

| Paso | Qué se hace en Iristrace | Quién | Registro |
|---|---|---|---|
| 1. Pedido del cliente | Se crea la **orden de trabajo** con el cliente, el sitio, el tipo de servicio, el alcance acordado, la fecha y el personal asignado. Antes de asignar, se verifica en ISOtools que cada persona esté habilitada. | Jefa de Operaciones | MIS-OPS-EJE-REG-001 |
| 2. Antes de empezar | En sitio se completa el **checklist previo**: personal y certificados, identificación, EPP, herramientas y equipos, permisos del cliente y condiciones del área, con fotos. Si un punto crítico no cumple, el trabajo no empieza. | Supervisor de campo | MIS-OPS-CHK-FOR-001 |
| 3. Durante el trabajo | Fotos del antes y del después, materiales usados, novedades e imprevistos. Un daño, un faltante o un trabajo mal hecho se reporta en el momento. | Técnicos y Supervisor | MIS-OPS-EJE-REG-002 |
| 4. Cierre | **Informe técnico**: qué se hizo, mediciones, estado final, recomendaciones. Control de herramientas y materiales de regreso. | Supervisor de campo | MIS-OPS-EJE-REG-002 |
| 5. Conformidad del cliente | **Acta de entrega y conformidad** firmada por el cliente en el dispositivo; si el formulario no permite firma, foto del acta firmada en papel. Sin conformidad no se factura. | Supervisor de campo | MIS-OPS-ENT-FOR-001 |
| 6. Satisfacción | **Encuesta de satisfacción** de 5 preguntas, respondida por el cliente al cierre o enviada después por enlace. | Supervisor o Jefa de Operaciones | MIS-OPS-SAT-FOR-001 |
| 7. Reporte al cliente | Se envía al cliente el reporte del trabajo (informe técnico, fotos y acta) generado en Iristrace, en PDF, el mismo día o el siguiente día hábil. | Jefa de Operaciones | Copia en Iristrace |
| 8. Facturación | La factura lleva el número de la orden de trabajo. | Contabilidad | APO-FIN-FAD-REG-001 |

## Campos mínimos de cada formulario

| Formulario en Iristrace | Campos mínimos |
|---|---|
| Orden de trabajo (MIS-OPS-EJE-REG-001) | Número; cliente; sitio; contacto del cliente; tipo de servicio (preventivo, correctivo, adecuación); alcance acordado y referencia de la cotización aprobada; fecha programada; personal asignado (propio y de terceros, con su empresa); verificación de habilitación en ISOtools (sí o no). |
| Checklist previo (MIS-OPS-CHK-FOR-001) | Los campos del formato MIS-OPS-CHK-FOR-001: personal, identificación, certificados, EPP, herramientas y equipos (calibrados cuando aplique), permisos del cliente, condiciones del área; fotos; firma del Supervisor. |
| Informe técnico (MIS-OPS-EJE-REG-002) | Trabajo realizado; mediciones y valores encontrados y dejados; materiales y repuestos usados; fotos del antes y del después; novedades; recomendaciones al cliente; herramientas y materiales de regreso completos (sí o no). |
| Acta de entrega y conformidad (MIS-OPS-ENT-FOR-001) | Trabajo entregado conforme a lo acordado (sí, con observaciones, no); observaciones del cliente; nombre, cargo y firma de quien recibe; fecha y hora. |
| Encuesta de satisfacción (MIS-OPS-SAT-FOR-001) | Las 5 preguntas del formato MIS-OPS-SAT-FOR-001. |

## Plantillas de Iristrace: formato libre con datos mínimos

Cada cliente trabaja a su manera, así que las plantillas de servicio no son iguales para todos. Lo que no cambia son los datos que STARTEC necesita recoger en cada servicio. Toda plantilla de servicio parte de la plantilla «BASE STARTEC · Servicio» y tiene cuatro secciones:

| Sección | ¿Se puede cambiar? | Qué recoge | Registro que cubre |
|---|---|---|---|
| Datos del servicio (STARTEC) | No | ID de ticket, cliente, sitio, tipo de servicio, técnico responsable, personal que asiste, ubicación y hora de inicio | MIS-OPS-EJE-REG-001 |
| Seguridad antes de empezar (STARTEC) | No | Personal habilitado e identificado, equipo de protección, autorización de ingreso, herramientas y equipos | MIS-OPS-CHK-FOR-001 |
| Trabajo según el formato del cliente | Sí, libre | Las preguntas propias de cada cliente: inspección, mediciones, equipos, formato del banco, fotos del antes | MIS-OPS-EJE-REG-002 |
| Cierre y conformidad (STARTEC) | No | Fotos del después, materiales, novedades, herramientas de regreso, hora de fin, conformidad, nombre y firma de quien recibe, calificación del cliente | MIS-OPS-EJE-REG-002, MIS-OPS-ENT-FOR-001 y MIS-OPS-SAT-FOR-001 |

Reglas:

- **Nombres fijos:** las preguntas de las secciones (STARTEC) se escriben siempre igual en todas las plantillas. El tablero de seguimiento las usa para unir los datos de todos los clientes.
- **Una plantilla por cliente y tipo de servicio,** por ejemplo «Banco X · Inspección». Se crea duplicando la base y cambiando solo la sección libre.
- **Respuestas críticas:** un «No» en personal habilitado, equipo de protección, autorización de ingreso o herramientas detiene el trabajo y queda como alerta. Un «No» en la conformidad del cliente y una calificación de 1 o 2 también son alertas.
- **Personas:** los nombres del personal no se escriben como opciones de la plantilla. Iristrace registra quién llena cada formulario.
- **Cambios:** toda modificación de una plantilla sube su versión en Iristrace. Si cambia una sección (STARTEC), se anota en la bitácora de este instructivo.
- **Plantillas anteriores:** las de mantenimiento correctivo, inspección y hoja de ruta siguen en uso hasta tener su versión con los bloques (STARTEC). Después se archivan; sus registros no se borran.

Formularios internos, que no dependen del cliente:

| Plantilla | Quién la llena | Frecuencia |
|---|---|---|
| MIS-OPS-SNC-REG-001 · Trabajo no conforme y garantía | Jefa de Operaciones | Cuando ocurra |
| APO-ADM-SEG-REG-003 · Inventario mensual de herramientas | Jefa de Operaciones | Mensual |
| MIS-OPS-EQM-REG-002 · Inspección de arneses y líneas de vida | Jefa de Operaciones o Supervisor | Semestral |
| MIS-OPS-EQM-REG-002 · Verificación interna de equipos de medición | Jefa de Operaciones | Semestral |
| EST-DIR-EME-REG-001 · Simulacro de emergencia | Gestión y Control | Anual |

## Seguimiento semanal

Cada lunes, la Jefa de Operaciones revisa en Iristrace:

1. **Trabajos abiertos y atrasados:** órdenes sin cerrar después de su fecha programada.
2. **Cierres incompletos:** trabajos sin informe técnico, sin conformidad o sin encuesta.
3. **Novedades y hallazgos:** todo daño, reclamo, trabajo rehecho o conformidad «no» se registra como no conformidad en ISOtools (EST-SGC-NCF-PRO-001).
4. **Encuestas con nota baja:** toda respuesta de 1 o 2 se llama al cliente en la semana y se registra como queja si corresponde.

## Respaldo y acceso

- Cada persona usa su propio usuario de Iristrace; nadie comparte cuentas.
- Al dar de baja a un colaborador o a un tercero, su usuario se desactiva el mismo día.
- **Dónde está el registro:** el registro original de cada servicio es el formulario llenado en Iristrace. No hace falta guardar cada reporte por separado.
- **Tablero de seguimiento:** el tablero de Looker Studio consulta los datos de Iristrace y conserva su historial. Es la herramienta de seguimiento y análisis de los indicadores (ISO 9001, 9.1). Solo lo ven los usuarios autorizados, nunca cualquiera con el enlace.
- **Respaldo:** el primer día hábil de cada mes, la Jefa de Operaciones exporta los datos del mes anterior (Excel o CSV) a la carpeta de Drive «Registros de operaciones». Así se conservan aunque termine la suscripción o cambie la plataforma (EST-SGC-INT-MAT-001).
- **Integridad:** un formulario cerrado no se edita. Si hay que corregir algo, se agrega un comentario en Iristrace con la corrección, y queda registrado quién la hizo.

## Indicadores de gestión

Se calculan cada mes con los datos de Iristrace:

- **Cierre a tiempo:** (Órdenes cerradas hasta su fecha programada / Órdenes programadas en el mes) × 100. Meta: 90% o más.
- **Cierre completo:** (Órdenes con checklist, informe técnico y conformidad firmada / Órdenes cerradas) × 100. Meta: 100%.
- **Satisfacción del cliente:** promedio de la encuesta (escala 1 a 5). Meta: 4,5 o más.
- **Conformidad al primer intento:** (Entregas conformes sin observaciones / Entregas totales) × 100. Meta: 95% o más.

## Registros generados

| Código del registro | Nombre del registro | Responsable del archivo | Retención |
|---|---|---|---|
| MIS-OPS-EJE-REG-001 | Orden de trabajo (Iristrace) | Jefa de Operaciones | 5 años |
| MIS-OPS-EJE-REG-002 | Informe técnico de servicio (Iristrace) | Jefa de Operaciones | 5 años |
| MIS-OPS-ENT-FOR-001 | Acta de entrega y conformidad (Iristrace) | Jefa de Operaciones | 5 años |
| MIS-OPS-SAT-FOR-001 | Encuesta de satisfacción del cliente (Iristrace) | Jefa de Operaciones | 5 años |
| MIS-OPS-CHK-FOR-001 | Checklist previo al servicio (Iristrace) | Jefa de Operaciones | 5 años |
| MIS-OPS-SNC-REG-001 | Trabajo no conforme y garantía (Iristrace) | Jefa de Operaciones | 5 años |
| APO-ADM-SEG-REG-003 | Inventario mensual de herramientas (Iristrace) | Jefa de Operaciones | 5 años |
| MIS-OPS-EQM-REG-002 | Inspección de arneses y verificación de equipos de medición (Iristrace) | Jefa de Operaciones | 5 años |
| EST-DIR-EME-REG-001 | Informe de simulacro de emergencia (Iristrace) | Gestión y Control | 5 años |

## Bitácora de cambios

| Versión | Sección | Descripción del cambio | Fecha |
|---|---|---|---|
| 1.0 | — | Emisión inicial | 01/12/2026 |
| 1.1 | Plantillas de Iristrace; Respaldo y acceso; Registros generados | Se agregan las 10 plantillas con su código y sus reglas; Iristrace queda como registro original y el tablero de Looker Studio como herramienta de seguimiento; se agregan los registros de las fases 2 y 3. | 07/12/2026 |
| 1.2 | Plantillas de Iristrace | Formato libre por cliente con cuatro secciones, tres de ellas fijas de STARTEC; los formularios internos se mantienen. | 07/12/2026 |
