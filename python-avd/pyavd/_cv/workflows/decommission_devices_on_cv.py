# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from logging import getLogger
from typing import TYPE_CHECKING, cast

from pyavd._cv.api.arista.studio_topology.v1 import DecommissionStatus
from pyavd._cv.client.exceptions import CVDecommissionFailed

if TYPE_CHECKING:
    from pyavd._cv.client import CVClient

    from .models import CVDevice, DeployToCvResult

LOGGER = getLogger(__name__)


async def stage_devices_for_decommission_on_cv(
    devices: list[CVDevice],
    workspace_id: str,
    cv_client: CVClient,
) -> list[CVDevice]:
    """
    Stage the given devices for decommission in the CloudVision Workspace.

    CloudVision removes all device and interface tag assignments associated with successfully decommissioned devices.
    Tag definitions remain in CloudVision and are not deleted by AVD.

    Parameters:
        devices: Devices to decommission. Must have `serial_number` set and `exists_on_cv=True`.
        workspace_id: Workspace ID to stage the decommission in.
        cv_client: CloudVision client instance.

    Returns:
        List of CVDevice objects for which staging succeeded.

    Raises:
        CVClientBulkAPIError: If the staging request fails for any device.
    """
    serial_to_device = {device.serial_number: device for device in devices if device.serial_number is not None}

    if not (serial_numbers := list(serial_to_device)):
        return []

    LOGGER.info("stage_devices_for_decommission_on_cv: Staging %s device(s) for decommission.", len(serial_numbers))
    await cv_client.stage_devices_for_decommission(workspace_id=workspace_id, device_ids=serial_numbers)

    LOGGER.info("stage_devices_for_decommission_on_cv: Successfully staged %s device(s).", len(serial_numbers))
    return list(serial_to_device.values())


async def wait_for_device_decommission_staging_on_cv(
    devices: list[CVDevice],
    workspace_id: str,
    result: DeployToCvResult,
    cv_client: CVClient,
) -> None:
    """
    Wait for decommission staging to reach a terminal state for all given devices.

    Must be called before building the Workspace to ensure decommission staging is complete.

    Devices are appended to `result.removed_devices` only after every staging result reports SUCCESS.
    Any staging failure stops the workflow so the Workspace can be abandoned.

    Parameters:
        devices: List of CVDevices.
        workspace_id: Workspace ID to subscribe to.
        result: Result object updated in-place.
        cv_client: CloudVision client instance.

    Raises:
        CVDecommissionFailed: If any device fails decommission staging.
    """
    serial_to_device = {device.serial_number: device for device in devices if device.serial_number is not None}
    serial_numbers = list(serial_to_device)
    if not serial_numbers:
        return

    LOGGER.info("wait_for_device_decommission_staging_on_cv: Waiting for decommission staging for %s device(s).", len(serial_numbers))
    decommission_results = await cv_client.wait_for_device_decommission_staging(workspace_id=workspace_id, device_ids=serial_numbers)

    failure_details = []
    for decommission_result in decommission_results:
        if decommission_result.status == DecommissionStatus.SUCCESS:
            continue
        # Protobuf field is optional but wait_for_device_decommission_staging only returns terminal responses with a nonempty device_id
        serial = cast("str", decommission_result.key.device_id)
        device = serial_to_device.get(serial)
        device_identity = f"{device.hostname} ({serial})" if device and device.hostname else serial
        cv_error = decommission_result.error or "No error details provided by CloudVision"
        failure_details.append(f"{device_identity}: {decommission_result.status}, CloudVision error: {cv_error}")
    if failure_details:
        raise CVDecommissionFailed(failure_details=tuple(failure_details))

    for decommission_result in decommission_results:
        serial = decommission_result.key.device_id
        device = serial_to_device.get(serial) if serial is not None else None
        LOGGER.debug("wait_for_device_decommission_staging_on_cv: Decommission staging succeeded for device %s.", serial)
        if device:
            result.removed_devices.append(device)
    LOGGER.info("wait_for_device_decommission_staging_on_cv: Decommission staging succeeded for %s device(s).", len(decommission_results))
