from config.sys_config import PROJECT_NAME, PROJECT_VERSION


HEADER_WIDTH = 105


def get_header_name():
    return f"{PROJECT_NAME}{PROJECT_VERSION}"


def format_project_header(width=HEADER_WIDTH):
    header_name = get_header_name()
    inner_width = max(len(header_name), width - 2)
    border = f"/{'*' * inner_width}/"
    title = f"/{header_name.center(inner_width, '-')}/"
    return "\n".join((border, title, border))


def print_project_header():
    print(format_project_header())
