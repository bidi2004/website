try:
    import pymysql
    # Django checks mysqlclient version; spoof to satisfy requirement
    pymysql.version_info = (2, 2, 1, "final", 0)
    pymysql.__version__ = "2.2.1"
    pymysql.install_as_MySQLdb()
except Exception:
    pass
