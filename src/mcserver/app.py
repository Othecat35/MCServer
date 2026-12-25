import logging

from .shared import ansi


# Log handler
class ClearLineHandler(logging.StreamHandler):
    def emit(self, record):
        self.stream.write(ansi("first_column") + ansi("clear_line"))
        self.stream.flush()
        super().emit(record)


def main():
    import sys

    MIN_PYTHON_VERSION: tuple[int, int] = (3, 12)
    if sys.version_info < MIN_PYTHON_VERSION:
        sys.exit(
            f"MCServer requires Python {'.'.join(map(str, MIN_PYTHON_VERSION))} or newer."
        )

    if (sys.argv[1] if len(sys.argv) > 1 else "") == "uh...":
        from .mysterious import nothing_to_see_here_move_along

        nothing_to_see_here_move_along()

    import os

    from . import cli

    debug_mode: bool = os.getenv("MCSERVER_DEBUG") == "1"
    log_handler: ClearLineHandler = ClearLineHandler(sys.stdout)
    if debug_mode:
        log_handler.setFormatter(
            logging.Formatter("[%(levelname)s] [%(module)s]: %(message)s")
        )
        logging.basicConfig(
            level=logging.DEBUG,
            format="",
            handlers=[log_handler],
        )
    else:
        log_handler.setFormatter(logging.Formatter("[%(levelname)s]: %(message)s"))
        logging.basicConfig(
            level=logging.INFO,
            handlers=[log_handler],
        )

    sys.exit(cli.main())
