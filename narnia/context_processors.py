from narnia.crud import RESOURCES


def navigation(request):
    return {"resources": RESOURCES}
