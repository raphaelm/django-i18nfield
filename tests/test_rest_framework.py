import json
import pytest
from rest_framework.exceptions import ValidationError

from i18nfield.rest_framework import I18nField, I18nRestFrameworkEncoder
from i18nfield.strings import LazyI18nString


@pytest.mark.parametrize('string', (
    LazyI18nString('foo'),
    LazyI18nString({'en': 'foo', 'de': 'Foo'}),
))
def test_encode_json(string):
    assert json.loads(json.dumps(string, cls=I18nRestFrameworkEncoder)) == string.data


@pytest.mark.parametrize('value,expected', (
    ('something', {'en': 'something'}),
    (None, None),
    (LazyI18nString(1.5), {'en': '1.5'}),
    (LazyI18nString('foo'), {'en': 'foo'}),
    (LazyI18nString({'en': 'foo'}), {'en': 'foo'}),
    (LazyI18nString({'de': 'etwas'}), {'de': 'etwas'}),
    (LazyI18nString({}), {}),
    (LazyI18nString({'en': ''}), {'en': ''}),
    (1.5, {'en': '1.5'}),
    (None, None),
))
def test_i18n_field_representation(value, expected):
    assert I18nField().to_representation(value) == expected


@pytest.mark.parametrize('expected,value', (
    ('something', 'something'),
    (ValidationError, None),
    (LazyI18nString({'en': 'foo'}), {'en': 'foo'}),
    (LazyI18nString({'de': 'etwas'}), {'de': 'etwas'}),
    (ValidationError, {'xz': 'etwas'}),
    (ValidationError, {'xz': 2}),
    (LazyI18nString({'en': ''}), {'en': ''}),
    (LazyI18nString({}), {}),
    (ValidationError, 1.5),
))
def test_i18n_field_internalisation(value, expected):
    if expected is ValidationError:
        with pytest.raises(ValidationError):
            I18nField(allow_blank=True).to_internal_value(value)
    else:
        assert I18nField(allow_blank=True).to_internal_value(value) == expected


def test_i18n_field_internalisation_nullable():
    assert I18nField(allow_null=True).to_internal_value(None) == None


def test_i18n_field_internalisation_do_not_allow_blank():
    with pytest.raises(ValidationError):
        I18nField(allow_blank=False).to_internal_value(None)
    with pytest.raises(ValidationError):
        I18nField(allow_blank=False).to_internal_value({})
    with pytest.raises(ValidationError):
        I18nField(allow_blank=False).to_internal_value("")
    with pytest.raises(ValidationError):
        I18nField(allow_blank=False).to_internal_value({"en": ""})
