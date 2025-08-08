# students/templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter(name='color_by_category')
def color_by_category(category):
    # Define a mapping of categories to colors
    color_map = {
        'BSC': '#FFD700',  # Gold
        'ESC': '#ADD8E6',  # Light Blue
        'PCC': '#90EE90',  # Light Green
        'FCC': '#FFB6C1',  # Light Pink
        'SDC': '#D3D3D3',  # Light Gray
        'PEC': '#FFA500',  # Orange
        'PRI': '#00FFFF',  # Cyan
        'OEC': '#8A2BE2',  # Blue Violet
        'VAC': '#FF6347',  # Tomato
        'AUC': '#800000',  # Maroon
        'SIL': '#FF00FF',  # Magenta
        'SDP': '#0000FF',  # Blue
    }
    # Return the color for the given category, or a default color if not found
    return color_map.get(category.upper(), '#FFFFFF')  # Default to white

