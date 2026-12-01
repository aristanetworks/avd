# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from collections import ChainMap, UserDict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping
    from typing import Any

    from pyavd._utils.avd_templar import AVDTemplar


def template(template_file: str, template_vars: dict[str, Any] | ChainMap[str, Any], templar: AVDTemplar | None) -> Any:
    """
    Run Ansible Templar with template file.

    This function does not support the following Ansible features:
    - No template_* vars (rarely used)
    - The template file path is not inserted into searchpath, so "include" must be absolute from searchpath.
    - No configurable convert_data (we set it to True to match Ansible 2.19+)
    - Maybe something else we have not discovered yet...

    Args:
        template_file : str
            Path to Jinja2 template file
        template_vars : any
            Variables to use when rendering template
        templar : AVDTemplar | None
            Instance of AVDTemplar wrapper containing Ansible Templar, DataLoader, and searchpath

    Returns:
        Any
            The rendered template result. Can be of any type depending on the template.
    """
    if templar is None:
        msg = "Jinja Templating is not implemented in pyavd"
        raise NotImplementedError(msg)

    template_file_path = templar.loader.path_dwim_relative_stack(templar.searchpath, "", template_file)

    # Ansible only supports concrete dicts as ChainMap layers. Reuse UserDict data to avoid copying
    # cached lazy mappings, and materialize other mappings only at the templating boundary.
    if isinstance(template_vars, ChainMap):
        template_vars = prepare_template_vars(template_vars)

    if templar.ansible_above_2_19:
        # New templar from ansible-core 2.19 and above
        from ansible.template import trust_as_template  # noqa: PLC0415 # pyright: ignore reportAttributeAccessIssue

        j2template = trust_as_template(templar.loader.get_text_file_contents(template_file_path))  # pyright: ignore [reportAttributeAccessIssue]
        tmp_templar = templar.templar.copy_with_new_env(available_variables=template_vars)
        output = tmp_templar.template(j2template, escape_backslashes=False)

    else:
        # Legacy templar
        # TODO: Remove this once 2.19 is our minimal supported ansible-core version.
        from ansible.module_utils._text import to_text  # noqa: PLC0415

        j2template, _ = templar.loader._get_file_contents(template_file_path)
        j2template = to_text(j2template)  # pyright: ignore [reportCallIssue] because of the redirection in ansible-core newer versions

        with templar.templar.set_temporary_context(available_variables=template_vars):
            output = templar.templar.template(j2template, convert_data=True, escape_backslashes=False)

    return output


def prepare_template_vars(template_vars: ChainMap[str, Any]) -> ChainMap[str, Any]:
    """Flatten nested ChainMaps into concrete dictionary layers accepted by Ansible, preserving precedence and reusing cached data."""
    return ChainMap(*_template_var_layers(template_vars))


def _template_var_layers(mapping: Mapping[str, Any]) -> Iterator[dict[str, Any]]:
    if isinstance(mapping, ChainMap):
        for layer in mapping.maps:
            yield from _template_var_layers(layer)
    elif isinstance(mapping, UserDict):
        yield mapping.data
    elif isinstance(mapping, dict):
        yield mapping
    else:
        yield dict(mapping)
