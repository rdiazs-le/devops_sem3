# Integración continua

GitHub ejecuta ci.yml cada vez que se hace un push o una pull request. Así puedes comprobar si el cambio rompe algo antes de integrarlo.


Por un lado se comprueba el controlador de ROS 2. En una máquina con Ubuntu 24.04, GitHub instala ROS 2 Jazzy, colcon, pytest y el cliente de Prometheus para Python. Compila el paquete y ejecuta las pruebas con "colcon test --packages-select ros2_observability --return-code-on-test-failure". Una de ellas comprueba que el controlador rechaza la orden de 2,0 m/s** del experimento E2. 
Por otro lado se comprueba la configuración de Prometheus. GitHub usa promtool en la imagen de Docker Compose para comprobar que Prometheus puede leer prometheus.yml y las cinco reglas de alert_rules.yml.


Para comprobar el resultado, en GitHub, entramos en actions vemos la ejecución. Si falla la compilación, alguna prueba o la validación de Prometheus, GitHub marca como fallida esa comprobación. Se pueden descargar resultados-ros2-jazzy, que contiene el informe de las pruebas pytest.xml y el registro de lo que imprimieron stdout_stderr.log. 