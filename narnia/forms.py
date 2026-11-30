from django import forms

from narnia.crud import concrete_fields, mutable_fields

_forms = {}


def model_form(model, *, update=False):
    key = (model, update)
    if key not in _forms:
        fields = mutable_fields(model) if update else concrete_fields(model)
        if update and not fields:
            fields = concrete_fields(model)
        meta = type("Meta", (), {"model": model, "fields": [field.name for field in fields]})
        _forms[key] = type(
            f"{model.__name__}{'Update' if update else 'Create'}Form",
            (forms.ModelForm,),
            {"Meta": meta},
        )
    return _forms[key]
