import pymysql

# Patch pymysql to make it compatible with Django
pymysql.install_as_MySQLdb()

# Override version check
pymysql.version_info = (2, 2, 1, "final", 0)