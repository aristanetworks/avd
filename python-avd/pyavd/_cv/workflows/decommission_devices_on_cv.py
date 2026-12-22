# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from logging import getLogger
from typing import TYPE_CHECKING, cast

from pyavd._cv.api.arista.studio_topology.v1 import DecommissionStatus
from pyavd._cv.client.exceptions import CVDecommissionFailed, CVInvalidInputsError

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


async def reconcile_decommission_requests_on_cv(
    decommission_devices: list[CVDevice],
    deploy_devices: list[CVDevice],
    workspace_id: str,
    cv_client: CVClient,
) -> list[str]:
    """
    Reconcile decommission requests without repeating the non-idempotent staging operation.

    Read all existing requests in the Workspace and fail the deployment if any of those devices are also targeted for deployment.
    Stage only devices without an existing request. Repeat this discovery after Workspace synchronization.

    Parameters:
        decommission_devices: Devices to decommission.
        deploy_devices: Devices targeted for deployment, used to detect conflicts with existing requests.
        workspace_id: Workspace ID to stage the decommission in.
        cv_client: CloudVision client instance.

    Returns:
        Device IDs with existing Workspace decommission requests outside decommission_devices, to await alongside those devices.

    Raises:
        CVClientBulkAPIError: If the staging request fails for any device.
        CVInvalidInputsError: If devices targeted for deployment have active decommission requests.
    """
    LOGGER.debug("reconcile_decommission_requests_on_cv: Getting existing decommission requests in Workspace %s.", workspace_id)
    decommission_requests = await cv_client.get_decommission_requests(workspace_id=workspace_id)
    existing_request_device_ids = [device_id for request in decommission_requests if (device_id := request.key.device_id)]
    existing_request_device_id_set = set(existing_request_device_ids)

    LOGGER.debug(
        "reconcile_decommission_requests_on_cv: Found %s existing request(s). Checking %s deployment device(s) for conflicts.",
        len(existing_request_device_ids),
        len(deploy_devices),
    )
    # Guarding against the hostname being an empty string (allowed by the dataclass)
    conflicting_devices = [
        f"{device.hostname} ({device.serial_number})" if device.hostname else device.serial_number
        for device in deploy_devices
        if device.serial_number is not None and device.serial_number in existing_request_device_id_set
    ]
    if conflicting_devices:
        msg = f"Cannot deploy devices with active decommission requests in Workspace '{workspace_id}': {', '.join(conflicting_devices)}."
        raise CVInvalidInputsError(msg)

    devices_to_stage = [device for device in decommission_devices if device.serial_number not in existing_request_device_id_set]
    LOGGER.debug(
        "reconcile_decommission_requests_on_cv: %s targeted device(s) already have requests, %s require staging.",
        len(decommission_devices) - len(devices_to_stage),
        len(devices_to_stage),
    )
    await stage_devices_for_decommission_on_cv(devices=devices_to_stage, workspace_id=workspace_id, cv_client=cv_client)
    decommission_device_id_set = {device.serial_number for device in decommission_devices if device.serial_number is not None}
    return [device_id for device_id in existing_request_device_ids if device_id not in decommission_device_id_set]


async def wait_for_device_decommission_staging_on_cv(
    devices: list[CVDevice],
    workspace_id: str,
    result: DeployToCvResult,
    cv_client: CVClient,
    extra_device_ids: list[str] | None = None,
) -> None:
    """
    Wait for decommission staging to reach a terminal state for all given devices.

    Must be called before building the Workspace to ensure decommission staging is complete.

    Devices are appended to `result.removed_devices` only after every staging result reports SUCCESS.
    Any staging failure stops the workflow so the Workspace can be abandoned, including failures for devices outside the deployment inputs.

    Parameters:
        devices: CVDevices targeted for decommission by this run.
        workspace_id: Workspace ID to subscribe to.
        result: Result object updated in-place.
        cv_client: CloudVision client instance.
        extra_device_ids: Additional IDs with existing decommission requests to await, outside the supplied devices.

    Raises:
        CVDecommissionFailed: If any device fails decommission staging.
    """
    serial_to_device = {device.serial_number: device for device in devices if device.serial_number is not None}
    device_ids = [*serial_to_device, *(extra_device_ids or [])]
    if not device_ids:
        return

    LOGGER.info("wait_for_device_decommission_staging_on_cv: Waiting for decommission staging for %s device(s).", len(device_ids))
    decommission_results = await cv_client.wait_for_device_decommission_staging(workspace_id=workspace_id, device_ids=device_ids)

    failure_details = []
    for decommission_result in decommission_results:
        if decommission_result.status == DecommissionStatus.SUCCESS:
            continue
        # Protobuf field is optional but wait_for_device_decommission_staging only returns terminal responses with a nonempty device_id
        device_id = cast("str", decommission_result.key.device_id)
        device = serial_to_device.get(device_id)
        device_identity = f"{device.hostname} ({device_id})" if device and device.hostname else device_id
        cv_error = decommission_result.error or "No error details provided by CloudVision"
        failure_details.append(f"{device_identity}: {decommission_result.status}, CloudVision error: {cv_error}")
    if failure_details:
        raise CVDecommissionFailed(failure_details=tuple(failure_details))

    for decommission_result in decommission_results:
        device_id = decommission_result.key.device_id
        device = serial_to_device.get(device_id) if device_id is not None else None
        LOGGER.debug("wait_for_device_decommission_staging_on_cv: Decommission staging succeeded for device %s.", device_id)
        if device:
            result.removed_devices.append(device)
    LOGGER.info("wait_for_device_decommission_staging_on_cv: Decommission staging succeeded for %s device(s).", len(decommission_results))
