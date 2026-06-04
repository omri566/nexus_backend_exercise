import pytest
from sqlalchemy.exc import IntegrityError

from app.services.products import _raise_integrity_error


def test_integrity_error_without_driver_diagnostics_is_reraised_unchanged():
    error = IntegrityError("statement", {}, RuntimeError("driver error"))

    with pytest.raises(IntegrityError) as raised:
        _raise_integrity_error(error)

    assert raised.value is error
