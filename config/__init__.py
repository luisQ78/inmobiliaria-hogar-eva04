import pymysql

# Permite usar PyMySQL como si fuera mysqlclient (evita compilar en Windows)
pymysql.version_info = (1, 4, 6, "final", 0)
pymysql.install_as_MySQLdb()
