from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """ Permet d'accéder à une valeur de dictionnaire avec une variable. """
    return dictionary.get(key)
