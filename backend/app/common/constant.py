from enum import Enum


class DataCenterColor(str, Enum):
    BLUE = "#85A5FF"
    CYAN = "#87E8DE"
    PURPLE = "#B37FEB"
    PINK = "#FFADD2"
    GRAY = "#D9D9D9"


DEFAULT_DATA_CENTER_COLOR = DataCenterColor.BLUE.value
