from __future__ import annotations

import logging


class LoggerFactory:
    @staticmethod
    def configure(log_level: str) -> None:
        root_logger = logging.getLogger()
        if root_logger.handlers:
            root_logger.setLevel(log_level)
            return

        logging.basicConfig(
            level=log_level,
            format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        )

    @staticmethod
    def get(name: str) -> logging.Logger:
        return logging.getLogger(name)
