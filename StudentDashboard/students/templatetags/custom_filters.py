# students/templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter(name='color_by_category')
def color_by_category(category):
    # Define a mapping of categories to colors
    color_map = {
        'Core': '#D3D3D3',  # Light gray
        'Elective': '#ADD8E6',  # Light blue
        'Lab': '#90EE90',  # Light green
        'Seminar': '#FFB6C1',  # Light pink
        'Project': '#FFD700',  # Gold
    }
    # Return the color for the given category, or a default color if not found
    return color_map.get(category, '#FFFFFF')  # Default to white
