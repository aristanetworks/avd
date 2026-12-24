# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import warnings
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pyavd._utils.json_path_to_string import json_path_to_string

if TYPE_CHECKING:
    from collections.abc import Sequence


class AristaAvdError(Exception):
    message: str

    def __init__(self, message: str = "An Error has occurred in an arista.avd plugin") -> None:
        self.message = message
        super().__init__(self.message)

    def as_host_error(self, hostname: str) -> AristaAvdHostError:
        """Add host context without modifying this error; structured categories override the conversion."""
        if isinstance(self, AristaAvdHostError):
            return self
        return AristaAvdHostError(self.message, host=hostname)


class AristaAvdHostError(AristaAvdError):
    host: str

    def __init__(self, message: str, *, host: str) -> None:
        if not isinstance(host, str):
            msg = "host must be a string"
            raise TypeError(msg)
        if not host:
            msg = "host must not be empty"
            raise ValueError(msg)
        self.host = host
        super().__init__(message)

    def __str__(self) -> str:
        return f"{self.message.removesuffix('.')} for host '{self.host}'."


class AristaAvdInvalidInputsError(AristaAvdError):
    def as_host_error(self, hostname: str) -> AristaAvdHostInvalidInputsError:
        """Add host context without modifying this error or replacing an existing host."""
        if isinstance(self, AristaAvdHostInvalidInputsError):
            return self
        return AristaAvdHostInvalidInputsError(self.message, host=hostname)


class AristaAvdHostInvalidInputsError(AristaAvdInvalidInputsError, AristaAvdHostError):
    """Invalid inputs attributed to a specific host."""


class AristaAvdMissingVariableError(AristaAvdError):
    variable: str | None

    def __init__(self, variable: str | None = None) -> None:
        super().__init__(self._init_variable(variable))

    def _init_variable(self, variable: str | None) -> str:
        """Store the missing variable and build its diagnostic."""
        self.variable = variable
        return f"'{variable}' is required but was not found."

    def as_host_error(self, hostname: str) -> AristaAvdHostMissingVariableError:
        """Rebuild this error with a hostname, preserving the missing variable."""
        if isinstance(self, AristaAvdHostMissingVariableError):
            return self
        return AristaAvdHostMissingVariableError(self.variable, host=hostname)


class AristaAvdHostMissingVariableError(AristaAvdMissingVariableError, AristaAvdHostError):
    def __init__(self, variable: str | None = None, *, host: str) -> None:  # pylint: disable=super-init-not-called
        message = self._init_variable(variable)
        AristaAvdHostError.__init__(self, message, host=host)


class AristaAvdWarning(UserWarning):
    """Inherit Python Warning class for AVD."""

    def __init__(self, message: str, host: str | None = None) -> None:
        self.message = message
        self.host = host
        # Initialize the parent UserWarning class
        super().__init__(self.message)

    def __str__(self) -> str:
        """Return the formatted string representation for the warning."""
        if self.host:
            return f"{self.message} for host '{self.host}'"
        return self.message

    @classmethod
    def emit(cls, message: str, host: str | None = None, stacklevel: int = 2) -> None:
        """Helper class method to raise/emit the warning directly."""
        # Creating an instance triggers __init__
        warning_instance = cls(message, host)
        # Raising it via warnings.warn triggers __str__ under the hood
        warnings.warn(warning_instance, category=cls, stacklevel=stacklevel)


class AvdDeprecationWarning(AristaAvdError, DeprecationWarning):  # noqa: N818
    def __init__(
        self,
        key: Sequence[str | int],
        new_key: str | None = None,
        remove_in_version: str | None = None,
        remove_after_date: str | None = None,
        url: str | None = None,
        *,
        removed: bool = False,
        conflict: bool = False,
        conflict_context: str | None = None,
    ) -> None:
        message = self._init_deprecation(
            key, new_key, remove_in_version, remove_after_date, url, removed=removed, conflict=conflict, conflict_context=conflict_context
        )
        super().__init__(message)

    def _init_deprecation(
        self,
        key: Sequence[str | int],
        new_key: str | None,
        remove_in_version: str | None,
        remove_after_date: str | None,
        url: str | None,
        *,
        removed: bool,
        conflict: bool,
        conflict_context: str | None,
    ) -> str:
        """Store deprecation inputs and metadata and build the raw diagnostic."""
        self._key = tuple(key)
        self._new_key = new_key
        self._url = url
        self._conflict_context = conflict_context
        messages = []
        self.path = json_path_to_string(self._key)
        self.version = remove_in_version
        self.date = remove_after_date
        self.removed = removed
        self.conflict = conflict

        if removed:
            messages.append(f"The input data model '{self.path}' was removed.")
        elif conflict and new_key:
            self.new_key_path = ".".join(item for item in [json_path_to_string(self._key[:-1]), new_key] if item)
            message = f"The input data model '{self.path}' is deprecated and cannot be used in conjunction with the new data model '{self.new_key_path}'"
            if conflict_context:
                message = f"{message} {conflict_context}"
            messages.append(f"{message}.")
        else:
            messages.append(f"The input data model '{self.path}' is deprecated.")

        if new_key and not conflict:
            messages.append(f"Use '{new_key}' instead.")

        if url:
            messages.append(f"See {url} for details.")

        return " ".join(messages)

    def as_host_error(self, hostname: str) -> AvdHostDeprecationWarning:
        """Preserve the deprecation category and metadata without modifying this warning."""
        if isinstance(self, AvdHostDeprecationWarning):
            return self
        return AvdHostDeprecationWarning(
            self._key,
            self._new_key,
            self.version,
            self.date,
            self._url,
            host=hostname,
            removed=self.removed,
            conflict=self.conflict,
            conflict_context=self._conflict_context,
        )


class AvdHostDeprecationWarning(AvdDeprecationWarning, AristaAvdHostError):  # noqa: N818
    """A deprecation attributed to a host, retaining its category and structured metadata."""

    def __init__(  # pylint: disable=super-init-not-called
        self,
        key: Sequence[str | int],
        new_key: str | None = None,
        remove_in_version: str | None = None,
        remove_after_date: str | None = None,
        url: str | None = None,
        *,
        host: str,
        removed: bool = False,
        conflict: bool = False,
        conflict_context: str | None = None,
    ) -> None:
        message = self._init_deprecation(
            key, new_key, remove_in_version, remove_after_date, url, removed=removed, conflict=conflict, conflict_context=conflict_context
        )
        AristaAvdHostError.__init__(self, message, host=host)


class AristaAvdDuplicateDataError(AristaAvdError):
    @dataclass(frozen=True, slots=True)
    class _Details:
        """Immutable context describing two conflicting objects."""

        context: str
        context_item_a: str
        context_item_b: str

    def __init__(self, context: str, context_item_a: str, context_item_b: str) -> None:
        super().__init__(self._init_context(context, context_item_a, context_item_b))

    def _init_context(self, context: str, context_item_a: str, context_item_b: str) -> str:
        """Store the immutable duplicate details and build their diagnostic."""
        self._details = self._Details(context, context_item_a, context_item_b)
        return f"Found duplicate objects with conflicting data while generating configuration for {context}. {context_item_a} conflicts with {context_item_b}."

    @property
    def context(self) -> str:
        return self._details.context

    @property
    def context_item_a(self) -> str:
        return self._details.context_item_a

    @property
    def context_item_b(self) -> str:
        return self._details.context_item_b

    def as_host_error(self, hostname: str) -> AristaAvdHostDuplicateDataError:
        """Rebuild this error with a hostname, preserving the original duplicate details."""
        if isinstance(self, AristaAvdHostDuplicateDataError):
            return self
        return AristaAvdHostDuplicateDataError(self.context, self.context_item_a, self.context_item_b, host=hostname)


class AristaAvdHostDuplicateDataError(AristaAvdDuplicateDataError, AristaAvdHostError):
    def __init__(self, context: str, context_item_a: str, context_item_b: str, *, host: str) -> None:  # pylint: disable=super-init-not-called
        message = self._init_context(context, context_item_a, context_item_b)
        # Initialize the host branch directly so the duplicate details are not initialized twice.
        AristaAvdHostError.__init__(self, message, host=host)


class AristaAvdModelDeprecationWarning(DeprecationWarning):
    """
    Inherit Python DeprecationWarning class for AVD.

    TODO: Not ideal with AvdDeprecationWarning already inheriting from AristaAvdError
          but this is our legacy we have to live with for now.
    """


class AristaAvdFutureBehaviorWarning(FutureWarning):
    """Warning for behavior that will change when a future-behavior knob becomes the default."""

    def __init__(self, message: str, *, version: str | None = None) -> None:
        self.message = message
        self.version = version
        super().__init__(message)

    @property
    def detailed_message(self) -> str:
        """Return the warning message including the version where the configuration becomes unsupported."""
        if self.version is None:
            return self.message
        return f"{self.message} This configuration will be rejected in AVD {self.version}."
