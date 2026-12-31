# Evidencias experimentales

Pruebas del **31 de diciembre de 2026** en el simulador con ROS 2 Jazzy, dominio 87 y descubrimiento local. El Prometheus de prueba recogió las métricas de `127.0.0.1:18000` cada 5 s y evaluó las reglas con el mismo intervalo. Entre pruebas se restauró la configuración normal y se dejaron pasar al menos 65 s para limpiar la ventana de un minuto.

Los CSV contienen las muestras y el estado de las cinco alertas, consultados aproximadamente cada segundo. Los tiempos se midieron desde la intervención hasta la primera observación de `Firing`. Una celda vacía indica que no había un valor numérico en esa consulta.

| Experimento | Hipótesis | Resultado observado | Detección | Exportación |
|---|---|---|---|---|
| E1. Normal | Recepción cercana a 10 Hz y alertas inactivas. | Durante 120 s se recibieron entre 9,94 y 10,00 Hz. Velocidades de 0,3 m/s y 0,1 rad/s, batería de 92,9 a 80,9 %, `up = 1` y las cinco alertas inactivas. | No aplica | [E1](mediciones/e1.csv) |
| E2. Comando inválido | El controlador rechaza el comando y se activa `InvalidRobotCommands`. | El controlador registró `Invalid command rejected`. El contador de comandos inválidos pasó de 0 a 1 y la alerta entró en `Firing`. | 6,1 s | [E2](mediciones/e2.csv) |
| E3. Pérdida de comandos | El monitor deja de recibir comandos y sigue sirviendo métricas. | `RobotCommunicationLost` entró en `Pending` a los 9,4 s y en `Firing` cuando el último comando llevaba 19,6 s sin renovarse. `up` siguió en 1. La alerta se desactivó al restaurar el publicador. | 19,6 s | [E3](mediciones/e3.csv) |
| E4. Frecuencia alta | El promedio de un minuto supera los 30 Hz y se activa `HighCommandFrequency`. | Se configuraron 50 Hz durante 93,3 s en cada ensayo. En la parte final se recibieron 44,56–45,01 Hz en el primero y 42,29–44,33 Hz en la repetición. El p95 del callback fue de unos 0,096 ms en ambos. | 50,0 s y 45,2 s | [E4](mediciones/e4.csv) · [Repetición](mediciones/e4-repeticion.csv) |
| E5. Exportador caído | `up` pasa a 0 y se activa `ROS2ExporterDown`. | `up` cayó a 0 y la alerta entró en `Pending` a los 5,3 s. Tras reiniciar el monitor, `up` volvió a 1. El contador de comandos pasó de 884 en la última muestra anterior a la parada a 23 en la primera tras el arranque. | 20,5 s | [E5](mediciones/e5.csv) |
| E6. Batería baja | Una lectura válida por debajo del 20 % activa `RobotBatteryLow`. | La alerta entró en `Pending` a los 7,1 s y en `Firing` con un 17,6 % de batería. Al arrancar de nuevo con batería normal, la lectura volvió al 99,6 % y la alerta se desactivó. | 17,2 s | [E6](mediciones/e6.csv) |

## Comandos y acciones

- **E1.** Se ejecutaron `ros2 run ros2_observability command_publisher`, `ros2 run ros2_observability robot_controller` y el monitor de la práctica con su puerto HTTP cambiado a `18000` en el lanzador temporal.
- **E2.** Se envió `ros2 topic pub --once -w 2 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 2.0}, angular: {z: 0.0}}'`. `-w 2` esperó a que estuvieran conectados el monitor y el controlador.
- **E3.** Se detuvo solo `command_publisher` con `SIGINT` y luego se volvió a arrancar con el comando de E1.
- **E4.** Se sustituyó el publicador normal por `ros2 topic pub -r 50 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.2}, angular: {z: 0.0}}'` y después se recuperó la publicación normal.
- **E5.** Se detuvo `robot_monitor` con `SIGINT` y se arrancó de nuevo con el mismo lanzador temporal.
- **E6.** Se reinició el controlador con `ros2 run ros2_observability robot_controller --ros-args -p initial_battery:=19.0`. Se consultó `/robot/status` con `ros2 topic echo --once /robot/status std_msgs/msg/String` antes y después del reinicio. Al acabar se usó el arranque normal de E1.

Para E5 y E6 se abrió una segunda sesión aislada con la misma configuración. Antes de E5 se envió un comando inválido y se esperó a que saliera de la ventana de un minuto. Así se pudo observar el reinicio del contador interno del controlador en E6.

## Interpretación

- **E2.** Para distinguir un fallo de programación de una acción intencionada hacen falta datos del emisor o sus registros. El contador solo indica que llegó un comando inválido.
- **E3.** `up = 1` significa que Prometheus sigue leyendo `/metrics`. El tiempo desde el último comando muestra que, mientras tanto, la comunicación ROS se ha interrumpido.
- **E4.** La frecuencia recibida quedó por debajo de los 50 Hz configurados y superó el umbral en ambos ensayos. La misma alerta puede aparecer por una prueba de carga o un cambio de configuración.
- **E5.** El monitor vuelve a crear sus contadores al arrancar. Ya había recibido 23 comandos cuando Prometheus hizo la primera recogida tras el reinicio.
- **E6.** El contador interno del controlador pasó de 1 a 0. El contador exportado por el monitor se mantuvo en 0 tras el reinicio del controlador. El monitor toma el nuevo valor como referencia y puede seguir acumulando los errores posteriores.
