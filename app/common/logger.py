import logging
import logging.handlers
import sys


class Loger:
    """
    initLog: init loger return a loger
    AppName: application name ,log-name is ${AppName}.log
    logLevel: DEBUG[debug],INFO[info]
    """

    def __init__(self, file_path, log_level):
        # 获取logger实例，如果参数为空则返回root logger
        self.loger = logging.getLogger()

        # 指定logger输出格式
        formatter = logging.Formatter(
            '[%(asctime)s]%(levelname)s[%(threadName)s][%(filename)s:%(lineno)d]: %(message)s')

        # 文件日志
        file_handler = logging.handlers.TimedRotatingFileHandler(file_path, when='D', interval=1, encoding='utf8')
        file_handler.suffix = "%Y-%m-%d_%H-%M-%S"

        file_handler.setFormatter(formatter)  # 可以通过setFormatter指定输出格式
        self.loger.addHandler(file_handler)

        if log_level == 'DEBUG' or log_level == 'debug':
            # 控制台日志
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.formatter = formatter  # 也可以直接给formatter赋值
            self.loger.addHandler(console_handler)
            # 指定日志的最低输出级别
            self.loger.setLevel(logging.DEBUG)
        elif log_level == 'INFO' or log_level == 'info':
            # 指定日志的最低输出级别
            self.loger.setLevel(logging.INFO)
        else:
            self.loger.setLevel(logging.INFO)

    def getLoger(self):
        return self.loger
