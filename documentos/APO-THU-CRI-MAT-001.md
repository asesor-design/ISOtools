---
codigo: APO-THU-CRI-MAT-001
titulo: Matriz de cargos críticos y seguimiento de confiabilidad
version: 1.1
fecha: 04/12/2026
firma_fecha: 
firma_version: 
firma_drive: 
drive: 
formato: xlsx
dueno: Gestión y Control
padre: APO-THU-MAN-001
relacion: Desarrolla
revision: Anual, o cuando cambie el organigrama o las funciones de un cargo
resumen: Qué cargos son críticos, sensibles o generales según el daño que podrían causar, qué controles de confiabilidad se aplican a cada nivel y cada cuánto, y quién verifica a quién (nadie se verifica a sí mismo).
---

# Matriz de cargos críticos y seguimiento de confiabilidad

> **Borrador 0.1.** Las frecuencias son criterio propio de STARTEC, pensado para cumplir el requisito de seguridad del personal de BASC. Antes de aprobarlo, compárelas con el Estándar BASC que entrega el capítulo y ajústelas si este pide algo más estricto.

## Objetivo

Identificar los cargos que, por su acceso a dinero, información, instalaciones de clientes o decisiones sobre terceros, podrían causar un daño grave a STARTEC, a sus clientes o a la cadena de suministro si se usaran mal. Para esos cargos se define un seguimiento de confiabilidad más estricto y periódico (BASC, seguridad del personal; ISO 9001, 7.1.2 y 7.2).

## Alcance

Todos los cargos del organigrama (EST-SGC-MAN-001), incluida la alta dirección. El personal de terceros que entra a sitios de clientes se controla a través de su empresa, con los criterios de APO-COM-EVP-PRO-001, y en sitio con la verificación del Supervisor de campo.

## Responsables

- **Gestión y Control:** evalúa los cargos, ejecuta los controles de todos los demás cargos y lleva el seguimiento en ISOtools.
- **Gerencia General:** aprueba la matriz y verifica, o encarga a un proveedor externo verificar, a Gestión y Control.
- **Junta de Accionistas o proveedor externo:** verifica a la Gerencia General.
- **Cada colaborador:** entrega a tiempo sus documentos y comunica cualquier cambio relevante (domicilio, procesos judiciales, conflictos de interés).

## Criterios de criticidad

Cada cargo se evalúa con seis preguntas. Cada «Sí» suma un punto.

| N° | Criterio | Pregunta |
|---|---|---|
| C1 | Dinero | ¿Aprueba, prepara o ejecuta pagos o cobros, o influye en a quién se le paga? |
| C2 | Información | ¿Accede a información confidencial de clientes, financiera o del personal? |
| C3 | Sitios de clientes | ¿Entra a instalaciones o equipos de clientes, o tiene llaves, herramientas o materiales de valor? |
| C4 | Terceros | ¿Decide o influye en qué proveedores, contratistas o personas se contratan? |
| C5 | Sistemas | ¿Administra un sistema o puede modificar registros (Iristrace, ISOtools, contabilidad, Drive)? |
| C6 | Firma | ¿Firma, aprueba o representa a la empresa ante clientes, terceros o autoridades? |

**Nivel:** 3 o más puntos = **Crítico** · 1 o 2 puntos = **Sensible** · 0 puntos = **General**.

## Evaluación de los cargos

| Cargo | C1 | C2 | C3 | C4 | C5 | C6 | Puntos | Nivel | Verificado por |
|---|---|---|---|---|---|---|---|---|---|
| Gerencia General | Sí | Sí | No | Sí | No | Sí | 4 | Crítico | Junta de Accionistas o proveedor externo |
| Gestión y Control | Sí | Sí | No | Sí | Sí | Sí | 5 | Crítico | Gerencia General o proveedor externo |
| Contabilidad | Sí | Sí | No | No | Sí | No | 3 | Crítico | Gestión y Control |
| Asistente contable | Sí | Sí | No | No | Sí | No | 3 | Crítico | Gestión y Control |
| Jefa de Operaciones | No | Sí | Sí | Sí | Sí | Sí | 5 | Crítico | Gestión y Control |
| Supervisor de campo | No | No | Sí | No | No | Sí | 2 | Sensible | Gestión y Control |
| Técnicos de campo | No | No | Sí | No | No | No | 1 | Sensible (Crítico si trabajan en áreas restringidas de clientes, como los etiquetados Diebold) | Gestión y Control |

Es normal que en una empresa de 15 personas la mayoría de los cargos administrativos salga crítica: son pocos y cada uno concentra acceso a dinero, información o sistemas.

## Controles por nivel

| Control | General | Sensible | Crítico | Registro y seguimiento |
|---|---|---|---|---|
| Verificación de identidad, títulos y referencias laborales | Al ingreso | Al ingreso | Al ingreso | Expediente del colaborador (APO-THU-SEL-PRO-001) |
| Certificado de antecedentes penales y consulta en Fiscalía | Al ingreso y cada año | Al ingreso y cada año | Al ingreso y cada año | ISOtools · Personal habilitado (ya vigente) |
| Visita domiciliaria | — | Al ingreso y cada 2 años | Al ingreso y cada 2 años | ISOtools · tipo «Visita Domiciliaria» |
| Declaración anual: actualización de datos, conflictos de interés y origen lícito de fondos | — | — | Cada año | ISOtools · tipo «Declaración Anual de Confiabilidad» |
| Consulta en listas restrictivas (nacionales e internacionales) | — | Al ingreso | Al ingreso y cada año | Expediente del colaborador |
| Acuerdo de confidencialidad firmado | — | Al ingreso | Al ingreso | Expediente del colaborador |
| Revisión de accesos a sistemas | — | — | Cada 3 meses | Inventario de infraestructura digital (EST-SGC-INT-MAT-001) |
| Vacaciones de al menos 5 días seguidos, con otra persona cubriendo el cargo | — | — | Cada año | Registro de vacaciones; el reemplazo reporta lo que encuentre |

**Pruebas adicionales:** algunas empresas BASC usan pruebas de confiabilidad, como el polígrafo, en cargos críticos. STARTEC no las adopta por ahora. Si el capítulo BASC o un cliente las exigen, se incorporan con consentimiento escrito del colaborador.

## Regla de oro: nadie se verifica a sí mismo

- Gestión y Control **no carga ni aprueba** su propia visita domiciliaria, declaración anual ni consulta de antecedentes. Los entrega a la Gerencia General, que los revisa y firma; si se cargan en ISOtools, la carga la hace o la valida la Gerencia General.
- La Gerencia General entrega los suyos a la Junta de Accionistas o a un proveedor externo de verificación.
- Si un control de cualquier cargo genera una alerta, Gestión y Control la reporta a la Gerencia General. Si la alerta es sobre Gestión y Control, la recibe directamente la Gerencia General.

## Señales de alerta a vigilar en cargos críticos

Cualquier colaborador que note estas señales las reporta por el canal de denuncias:

- Gastos o nivel de vida que no corresponden con sus ingresos.
- Negativa a tomar vacaciones o a dejar que otra persona revise su trabajo.
- Relación personal o económica no declarada con un proveedor, cliente o contratista.
- Pedidos de pago urgentes, a cuentas nuevas o fuera del procedimiento.
- Cambios en registros sin explicación, o accesos a sistemas fuera de horario.

Una señal no prueba nada: abre una revisión discreta que lidera la Gerencia General.

## Protección de datos personales

La visita domiciliaria, la consulta de antecedentes y la declaración anual tratan datos personales. Antes de aplicarlas, el colaborador firma un consentimiento informado que dice qué se verifica, para qué, quién lo ve y cuánto tiempo se guarda. La información se guarda con acceso restringido y solo la ven Gestión y Control y la Gerencia General.

## Personas con contrato de servicios profesionales

Un cargo puede ejercerlo una persona con contrato de servicios profesionales, sin afiliación al IESS por STARTEC. ISO 9001 y BASC no exigen que sea empleado: exigen que trabaje **bajo el control de la organización**, con funciones, autoridad y competencia definidas, y que reciba los mismos controles de confiabilidad que su cargo exige. Para eso:

| Requisito | Cómo se cumple |
|---|---|
| Funciones y autoridad por escrito | Contrato de servicios profesionales que nombre el cargo, las funciones del Manual del SGC (EST-SGC-MAN-001) y la autoridad que se le delega (por ejemplo, agente de cumplimiento). |
| Confidencialidad y propiedad de la información | Cláusulas de confidencialidad, de devolución de la información y de entrega de accesos al terminar el contrato. Las cuentas de los sistemas quedan a nombre de STARTEC. |
| Mismos controles de confiabilidad | Antecedentes, visita domiciliaria y declaración anual, según el nivel del cargo. En lugar de la afiliación IESS se exige el contrato vigente y el RUC activo. |
| Continuidad | Suplente designado, y documentación y accesos que la Gerencia General pueda recuperar si el contrato termina. |

**Por confirmar con un abogado:** que la relación de servicios profesionales esté bien sustentada frente a la normativa laboral.

## Expediente digital de cada persona

Cada persona tiene **dos carpetas** en Google Drive, que ISOtools crea sola la primera vez que se le carga un documento. La llave es la cédula: aunque el nombre se escriba distinto, el archivo cae en la carpeta correcta.

| Carpeta | Contenido | Quién tiene acceso |
|---|---|---|
| **Expediente general** · `CÉDULA - NOMBRE (Cargo)` | En la raíz: certificados habilitantes que carga la app (médico, riesgos de trabajo, IESS o contrato de servicios). Subcarpetas: **01 Ingreso y contrato** (hoja de vida, títulos, referencias, contrato, acuerdo de confidencialidad), **02 Capacitación y desempeño**, **03 Salida**. **Histórico:** versiones reemplazadas (la crea la app). | Gestión y Control, Gerencia General y la cuenta de servicio |
| **Confiabilidad (restringido)** · `CÉDULA - NOMBRE (Cargo)` | Antecedentes penales, Fiscalía, visitas domiciliarias, declaraciones anuales, consultas en listas y consentimiento informado. | Solo Gerencia General, Gestión y Control y la cuenta de servicio. El expediente de Gestión y Control lo custodia la Gerencia General. |

ISOtools envía automáticamente los documentos de confiabilidad a la carpeta restringida cuando está configurada (`carpeta_confiabilidad_id` en los secretos de la app). Los demás documentos del expediente (hoja de vida, contrato, evaluaciones) se archivan a mano en su subcarpeta.

## Organización de los controles

Todo control con vencimiento se lleva en ISOtools (Personal habilitado). Ahí tiene semáforo, avisos por correo 30, 15, 7 y 1 día antes, y cuenta para el indicador de cumplimiento. Los controles sin vencimiento quedan en el expediente.

| Control | Frecuencia | Lo ejecuta | Dónde queda | Aviso automático |
|---|---|---|---|---|
| Antecedentes penales y Fiscalía | Cada año | Gestión y Control (los de Gestión y Control, la Gerencia General) | ISOtools · carpeta restringida | Sí |
| Visita domiciliaria | Ingreso y cada 2 años (sensibles y críticos) | Gestión y Control o proveedor externo | ISOtools · carpeta restringida | Sí |
| Declaración anual de confiabilidad | Cada año (críticos) | El colaborador la firma; la revisa Gestión y Control (la de Gestión y Control, la Gerencia General) | ISOtools · carpeta restringida | Sí |
| Contrato de servicios profesionales | Cada año, o al renovarse | Gerencia General | ISOtools · expediente general | Sí |
| Certificados habilitantes (médico, riesgos de trabajo) | Según su vigencia | Gestión y Control | ISOtools · expediente general | Sí |
| Consulta en listas restrictivas | Ingreso y cada año (críticos) | Gestión y Control | Carpeta restringida | No: va en el calendario anual |
| Revisión de accesos a sistemas | Cada 3 meses (críticos) | Gestión y Control; la Gerencia General revisa los de Gestión y Control | Inventario de infraestructura digital | No: va en el calendario anual |
| Vacaciones con reemplazo | Cada año (críticos) | Gerencia General | Registro de vacaciones | No: va en el calendario anual |

**Cómo configurarlo en ISOtools:** en **Equipo**, abra la ficha de cada persona y marque como exigibles los documentos de su nivel. Por ejemplo, para un cargo crítico: Visita Domiciliaria y Declaración Anual de Confiabilidad; para quien factura: Contrato de Servicios Profesionales en lugar de Afiliación IESS. Desde ese momento, si falta o vence alguno, aparece en el panel y en los correos.

## Indicadores de gestión

- **Cargos críticos con controles al día:** (Colaboradores en cargos críticos con todos sus controles vigentes / Total de colaboradores en cargos críticos) × 100. Meta: 100%.
- **Alertas atendidas a tiempo:** (Alertas de confiabilidad revisadas en 10 días hábiles o menos / Total de alertas) × 100. Meta: 100%.

## Registros generados

| Código del registro | Nombre del registro | Responsable del archivo | Retención |
|---|---|---|---|
| APO-THU-CRI-MAT-001 | Matriz de cargos críticos (una versión por año) | Gestión y Control | 5 años |
| APO-THU-CRI-FOR-001 | Consentimiento informado para verificación de confiabilidad | Gestión y Control | 5 años después de la salida del colaborador |
| APO-THU-CRI-FOR-002 | Informe de visita domiciliaria | Gestión y Control | 5 años después de la salida del colaborador |
| APO-THU-CRI-FOR-003 | Declaración anual de confiabilidad | Gestión y Control | 5 años después de la salida del colaborador |
| APO-THU-CRI-REG-001 | Expediente de confiabilidad por colaborador (visitas, declaraciones, consultas y consentimientos); el expediente de Gestión y Control lo custodia el Gerente General | Gestión y Control | 5 años después de la salida del colaborador |

## Bitácora de cambios

| Versión | Sección | Descripción del cambio | Fecha |
|---|---|---|---|
| 0.1 | — | Borrador inicial | 30/11/2026 |
| 0.2 | Personas con contrato de servicios profesionales; Expediente digital; Organización de los controles | Personas sin afiliación IESS, carpetas general y restringida, y calendario de controles. | 30/11/2026 |
| 0.3 | Controles por nivel; Personas con contrato de servicios profesionales; Registros | Antecedentes y Fiscalía pasan de cada 3 meses a cada año; formatos de consentimiento, visita domiciliaria y declaración anual. | 01/12/2026 |
| 0.4 | Evaluación; Señales de alerta; Servicios profesionales | Sin referencias al oficial de cumplimiento ni a la UAFE; las señales de alerta las revisa la Gerencia General. | 01/12/2026 |
| 1.0 | Todo el documento | Versión para revisión y aprobación de la Gerencia General. | 04/12/2026 |
| 1.1 | Registros generados | Responsable del archivo unificado; custodia del expediente de Gestión y Control por el Gerente General. | 05/12/2026 |
