# Motor Industrial · Panel de Control

Dashboard interactivo para monitorear el estado operacional de un motor industrial. Analiza 4 variables de control — temperatura, vibración, voltaje y corriente — y clasifica cada lectura en uno de 4 niveles de riesgo.

## ¿Qué puedes hacer con esta app?

### 📊 Resumen
Indicadores clave del conjunto de datos: total de registros, porcentaje en zona segura, porcentaje en riesgo alto y temperatura promedio. Incluye distribución visual de la flota por nivel de riesgo.

### 🩺 Diagnóstico en vivo
Ingresa la lectura actual de los 4 sensores y obtén al instante el nivel de riesgo de cada parámetro, un veredicto operacional global y la acción recomendada.

### 📈 Análisis de datos
Distribución de cada variable por nivel de riesgo, promedios comparativos y correlaciones entre sensores.

### 🤖 Modelo de Machine Learning
Regresión Lineal Simple entrenada con los datos del motor: predice la vibración esperada a partir de la temperatura. Muestra la ecuación del modelo, métricas de precisión (R², MAE, RMSE), detección de sobreentrenamiento y predicción en vivo.

### 📋 Referencia operacional
Tabla de umbrales por parámetro, alertas críticas y regla de operación segura.

### 🔍 Análisis de registros
Filtra por condición operacional, revisa hallazgos automáticos e inspecciona registros individuales con diagnóstico completo.

## Niveles de riesgo

| Nivel | Acción |
|---|---|
| 🟢 Normal | Sin acción requerida |
| 🟡 Riesgo bajo | Monitorear con mayor frecuencia |
| 🟠 Riesgo moderado | Programar mantenimiento |
| 🔴 Riesgo alto | Detener el equipo de inmediato |

## Rangos de operación segura

| Parámetro | Zona segura |
|---|---|
| 🌡️ Temperatura | 30 – 60 °C |
| 📳 Vibración | 0 – 5 mm/s |
| ⚡ Voltaje | 380 – 420 V |
| 🔌 Corriente | 10 – 20 A |

> Si dos o más parámetros están en riesgo moderado o alto al mismo tiempo, el sistema recomienda detener el equipo.

## Configuración de Supabase

### 1 · Crear la tabla

En tu proyecto de Supabase ve a **SQL Editor** y ejecuta:

```sql
CREATE TABLE motor_sensor_data (
  id          bigserial PRIMARY KEY,
  voltage     numeric,
  current     numeric,
  temperature numeric,
  vibration   numeric,
  label       text
);
```

### 2 · Insertar los datos del CSV

En Supabase ve a **Table Editor → motor_sensor_data → Insert → Import data from CSV** y sube el archivo `industrial_motor_sensor_data_8000csv.csv` que está incluido en esta carpeta.

### 3 · Obtener las credenciales

En tu proyecto de Supabase ve a **Project Settings → API** y copia:
- **Project URL** → es tu `SUPABASE_URL`
- **anon public key** → es tu `SUPABASE_KEY`

Pégalas en `.streamlit/secrets.toml`:

```toml
SUPABASE_URL = "https://TU-PROYECTO.supabase.co"
SUPABASE_KEY = "TU_ANON_KEY"
SUPABASE_TABLE = "motor_sensor_data"
```
