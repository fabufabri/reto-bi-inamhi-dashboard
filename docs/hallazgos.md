# Hallazgos y acciones – ETL y dashboard de priorización de lluvias

Los resultados descritos corresponden a la ejecución del notebook ETL con copias locales de HTML/JSON y a las comprobaciones posteriores de los datos almacenados en PostgreSQL y consumidos por la API y el dashboard. La ejecución del notebook se realizó sin `DATABASE_URL`; la integración posterior se verificó de forma independiente en Docker, mediante consultas SQL, endpoints y pruebas de interfaz. Los valores y escenarios se describen diferenciando los resultados experimentales de las observaciones meteorológicas reales.

## Hallazgo 1 – El Top 5 BASE está concentrado en localidades con alerta extrema

- **Escenario/filtros:** BASE, sin filtros.
- **Resultado:** 12 localidades integradas; 7 ALTA, 3 MEDIA y 2 BAJA.
- **Top 5:** Durán (33,0 mm; IPM 6; posición 1), Manta (32,3 mm; IPM 6; posición 2), Cuenca (23,2 mm; IPM 5; posición 3), Santo Domingo (20,3 mm; IPM 5; posición 4) y Guayaquil (17,1 mm; IPM 5; posición 5).
- **Interpretación:** el grupo prioritario combina acumulación pronosticada y puntuación de alerta. En esta captura, 9 localidades reciben 4 puntos de alerta, 1 recibe 3 y 2 reciben 2.
- **Acción sugerida:** el equipo responsable puede revisar primero el Top 5 y contrastar la información con los avisos oficiales vigentes.
- **Limitación:** el catálogo contiene 12 puntos; las alertas regionales se asignan a localidades por región. El IPM no es una alerta oficial.

## Hallazgo 2 – El cambio controlado de precipitación altera el orden de Manta

- **Escenario:** CAMBIO_LLUVIA frente a BASE.
- **Resultado:** Manta pasa de 32,3 mm a 75,0 mm; IPM de 6 a 7; posición de 2 a 1. Durán conserva 33,0 mm e IPM 6, pero desciende de la posición 1 a la 2. La clase de ambas localidades permanece ALTA.
- **Interpretación:** editar una sola hora de precipitación puede cambiar la puntuación y el orden de priorización.
- **Acción sugerida:** revisar la sensibilidad del ranking cada vez que se actualice el pronóstico; verificar las localidades cuyo IPM o posición cambia.
- **Limitación:** es una modificación experimental del dato, no una observación meteorológica real.

## Control de calidad – duplicación HTML

- **Escenario:** DUPLICADO_HTML frente a BASE.
- **Resultado:** las tarjetas duplicadas detectadas pasan de 4 a 5; las alertas únicas permanecen en 3. La prueba del notebook confirma que IPM, clase y posición son idénticos a BASE.
- **Interpretación:** la deduplicación evita que la tarjeta repetida altere la decisión.
- **Acción sugerida:** conservar la clave de deduplicación `nivel + región + fenómeno + vigencia` como control de calidad.

## Hallazgo 3 – Desplazamiento de Durán por el cambio controlado

- **Escenario:** CAMBIO_LLUVIA frente a BASE.
- **Resultado:** Durán pasa de la posición 1 a la 2 cuando Manta aumenta a 75,0 mm y ocupa el primer lugar. Durán mantiene sus 33,0 mm e IPM 6.
- **Interpretación:** el ranking es relativo: una localidad puede descender aunque sus propios valores no cambien, cuando otra localidad aumenta su prioridad.
- **Acción sugerida:** comunicar tanto la localidad que asciende como la que pierde posición; no interpretar el cambio como deterioro de Durán.
