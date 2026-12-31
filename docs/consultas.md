# Consultas PromQL

Deja los nodos en marcha un minuto antes de probar las consultas en [Prometheus](http://127.0.0.1:9090/query).

| Objetivo | Consulta | Interpretación |
|---|---|---|
| Disponibilidad | `up{job="ros2_robot"}` | `1` si Prometheus pudo recoger las métricas en el último intento y `0` si falló. |
| Mensajes acumulados | `ros2_messages_total{job="ros2_robot"}` | Total recibido desde que arrancó el monitor, con una serie por topic. |
| Frecuencia de comandos (1 min) | `rate(ros2_messages_total{job="ros2_robot",topic="/cmd_vel"}[1m])` | Comandos recibidos por segundo, en Hz. Con el publicador normal se esperan unos 10 Hz. |
| Velocidad lineal | `ros2_linear_velocity_mps{job="ros2_robot"}` | Última velocidad lineal finita solicitada, en m/s. |
| Velocidad angular | `ros2_angular_velocity_radps{job="ros2_robot"}` | Última velocidad angular finita solicitada, en rad/s. |
| Comandos inválidos (1 min) | `increase(ros2_invalid_commands_total{job="ros2_robot"}[1m])` | Incremento estimado de comandos inválidos durante el último minuto. |
| Batería | `ros2_robot_battery_percent{job="ros2_robot"}` | Último porcentaje válido de batería. `NaN` indica que el monitor aún no tiene una lectura válida. `0` indica batería agotada. |
| Tiempo desde el último comando | `time() - ros2_last_message_timestamp_seconds{job="ros2_robot"}` | Segundos entre la evaluación de la consulta y el último comando recibido que Prometheus ha recogido. |
| Errores (1 min) | `increase(ros2_robot_errors_total{job="ros2_robot"}[1m])` | Incremento estimado de errores del controlador observados por el monitor durante el último minuto. |
| Percentil 95 del callback (1 min) | `histogram_quantile(0.95, rate(ros2_callback_duration_seconds_bucket{job="ros2_robot"}[1m]))` | Duración de procesamiento estimada, en segundos, por debajo de la cual queda aproximadamente el 95 % de los callbacks. |
| Duración media del callback (1 min) | `rate(ros2_callback_duration_seconds_sum{job="ros2_robot"}[1m]) / rate(ros2_callback_duration_seconds_count{job="ros2_robot"}[1m])` | Tiempo total de procesamiento dividido por el número de callbacks de la ventana, en segundos por callback. |

## Notas de la prueba

- El publicador está configurado a 10 Hz. En Prometheus vimos 9,96 Hz a partir de los comandos que recibió el monitor en el último minuto. Si se pierden mensajes, ese valor puede bajar.
- El callback tardó 0,041 ms de media. El p95 fue de 0,096 ms, así que aproximadamente el 95 % de los callbacks terminó en ese tiempo o menos. El p95 se estima a partir de los intervalos del histograma.
