# Pruebas de regresión

En el experimento E2, el controlador rechazó un comando de 2,0 m/s y aumentó su contador de errores. Si se cambia el límite, ese mismo comando podría pasar como válido. La prueba permite detectar ese fallo.

test_command_validation.py pasa mensajes Twist directamente al controlador y comprueba cuánto aumenta su contador. Un comando válido no suma errores y cada comando inválido suma uno. Los ocho casos incluyen el comando del E2, los límites de ±1,0 m/s y ±2,0 rad/s, valores fuera de rango y valores no finitos. La prueba usa un nodo aislado con descubrimiento desactivado y no requiere Prometheus ni Grafana.

Desde la raíz del proyecto, en Ubuntu 24.04 con ROS 2 Jazzy, colcon y `python3-pytest` instalados:

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select ros2_observability
source install/setup.bash
colcon test --packages-select ros2_observability --return-code-on-test-failure
colcon test-result --verbose
```

La ejecución local pasó los 8 casos. En una copia temporal se cambió el límite lineal de 1,0 a 2,0 m/s. Al repetir el caso E2, la prueba falló porque el contador se quedó en 0 y esperaba 1.
El informe se genera en build/ros2_observability/pytest.xml. 
