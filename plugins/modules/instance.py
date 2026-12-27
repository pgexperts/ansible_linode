#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains all of the functionality for Linode instances."""

from __future__ import absolute_import, division, print_function

import copy
import json
from typing import Any, Dict, List, Optional, Union, cast

import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.instance as docs
import linode_api4
import polling
from ansible_collections.linode.cloud.plugins.module_utils.linode_common import (
    LinodeModuleBase,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_docs import (
    global_authors,
    global_requirements,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    drop_empty_strings,
    filter_null_values,
    filter_null_values_recursive,
    generate_device_suffixes,
    handle_updates,
    matching_keys_eq,
    paginated_list_to_json,
    parse_linode_types,
    poll_condition,
    pop_and_compare_optional_attribute,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_networking import (
    auto_alloc_ranges_equivalent,
)
from ansible_collections.linode.cloud.plugins.module_utils.modules.instance import (
    linode_interfaces,
)
from ansible_collections.linode.cloud.plugins.module_utils.modules.instance.util import (
    resolve_terminal_status,
)
from ansible_specdoc.objects import (
    FieldType,
    SpecDocMeta,
    SpecField,
    SpecReturnValue,
)

try:
    from linode_api4 import (
        ApiError,
        Config,
        ConfigInterface,
        Disk,
        ExplicitNullValue,
        Firewall,
        Instance,
        StackScript,
        Volume,
    )
except ImportError:
    # handled in module_utils.linode_common
    pass

MB_PER_GB = 1024
MAX_DEVICE_LIMIT = 64
MIN_DEVICE_LIMIT = 8

linode_instance_metadata_spec = {
    "user_data": SpecField(
        type=FieldType.string,
        no_log=True,
        description=[
            "The user-defined data to supply for the Linode through the Metadata service."
        ],
    ),
    "user_data_encoded": SpecField(
        type=FieldType.bool,
        description=[
            "Whether the user_data field content is already encoded in Base64."
        ],
        default=False,
    ),
}

linode_instance_disk_spec = {
    "authorized_keys": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=[
            "A list of SSH public key parts to deploy for the root user."
        ],
    ),
    "authorized_users": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=["A list of usernames."],
    ),
    "filesystem": SpecField(
        type=FieldType.string,
        description=["The filesystem to create this disk with."],
    ),
    "disk_encryption": SpecField(
        type=FieldType.string,
        description="**READ ONLY** The disk encryption status of this disk. "
        + "This value is set at the Linode level.",
        choices=["enabled", "disabled"],
    ),
    "image": SpecField(
        type=FieldType.string,
        description=["An Image ID to deploy the Disk from."],
    ),
    "label": SpecField(
        type=FieldType.string,
        required=True,
        description=["The label to give this Disk."],
    ),
    "root_pass": SpecField(
        type=FieldType.string,
        no_log=True,
        description=["The root user’s password on the newly-created Linode."],
    ),
    "size": SpecField(
        type=FieldType.integer,
        required=True,
        editable=True,
        description=["The size of the Disk in MB."],
    ),
    "stackscript_id": SpecField(
        type=FieldType.integer,
        description=[
            "The ID of the StackScript to use when creating the instance.",
            "See the [Linode API documentation]"
            "(https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).",
        ],
    ),
    "stackscript_data": SpecField(
        type=FieldType.dict,
        no_log=True,
        description=[
            "An object containing arguments to any User Defined Fields present in "
            "the StackScript used when creating the instance.",
            "Only valid when a stackscript_id is provided.",
            "See the [Linode API documentation]"
            "(https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).",
        ],
    ),
}

linode_instance_device_spec = {
    "disk_label": SpecField(
        type=FieldType.string,
        description=["The label of the disk to attach to this Linode."],
    ),
    "disk_id": SpecField(
        type=FieldType.integer,
        description=["The ID of the disk to attach to this Linode."],
    ),
    "volume_id": SpecField(
        type=FieldType.integer,
        description=["The ID of the volume to attach to this Linode."],
    ),
}

linode_instance_devices_spec = {
    f"sd{k}": SpecField(
        type=FieldType.dict,
        description=[f"The device to be mapped to /dev/sd{k}"],
        suboptions=linode_instance_device_spec,
    )
    for k in generate_device_suffixes(MAX_DEVICE_LIMIT)
}

linode_instance_helpers_spec = {
    "devtmpfs_automount": SpecField(
        type=FieldType.bool,
        description=[
            "Populates the /dev directory early during boot without udev."
        ],
    ),
    "distro": SpecField(
        type=FieldType.bool,
        description=["Helps maintain correct inittab/upstart console device."],
    ),
    "modules_dep": SpecField(
        type=FieldType.bool,
        description=[
            "Creates a modules dependency file for the Kernel you run."
        ],
    ),
    "network": SpecField(
        type=FieldType.bool,
        description=["Automatically configures static networking."],
    ),
    "updatedb_disabled": SpecField(
        type=FieldType.bool,
        description=["Disables updatedb cron job to avoid disk thrashing."],
    ),
}

linode_instance_interface_ipv4_spec = {
    "vpc": SpecField(
        type=FieldType.string,
        default=None,
        description=["The IP from the VPC subnet to use for this interface."],
    ),
    "nat_1_1": SpecField(
        type=FieldType.string,
        description=[
            "The public IPv4 address assigned to the Linode "
            "will be 1:1 with the VPC IPv4 address."
        ],
    ),
}

linode_instance_interface_spec = {
    "purpose": SpecField(
        type=FieldType.string,
        required=True,
        description=["The type of interface."],
        choices=["public", "vlan", "vpc"],
    ),
    "primary": SpecField(
        type=FieldType.bool,
        default=False,
        description=["Whether this is a primary interface"],
    ),
    "subnet_id": SpecField(
        type=FieldType.integer,
        description=["The ID of the VPC subnet to assign this interface to."],
    ),
    "ipv4": SpecField(
        type=FieldType.dict,
        description=["The IPv4 configuration for this interface. (VPC only)"],
        suboptions=linode_instance_interface_ipv4_spec,
    ),
    "ipv6": SpecField(
        type=FieldType.dict,
        description=[
            "The IPv6 configuration for this interface. (VPC only)",
            "NOTE: IPv6 VPCs may not currently be available to all users.",
        ],
        suboptions={
            "is_public": SpecField(
                type=FieldType.bool,
                description=[
                    "If true, connections from the interface to IPv6 addresses outside the VPC, "
                    + "and connections from IPv6 addresses outside the VPC to the interface "
                    + "will be permitted."
                ],
            ),
            "slaac": SpecField(
                type=FieldType.list,
                element_type=FieldType.dict,
                description=[
                    "An array of SLAAC prefixes to use for this interface."
                ],
                suboptions={
                    "range": SpecField(
                        type=FieldType.string,
                        description=[
                            "A SLAAC prefix to add to this interface, "
                            "or `auto` for a new IPv6 prefix to be automatically allocated."
                        ],
                    )
                },
            ),
            "ranges": SpecField(
                type=FieldType.list,
                element_type=FieldType.dict,
                description=[
                    "An array of SLAAC prefixes to use for this interface."
                ],
                suboptions={
                    "range": SpecField(
                        type=FieldType.string,
                        description=[
                            "A prefix to add to this interface, "
                            "or `auto` for a new IPv6 prefix to be automatically allocated."
                        ],
                    )
                },
            ),
        },
    ),
    "label": SpecField(
        type=FieldType.string,
        description=[
            "The name of this interface.",
            "Required for vlan purpose interfaces.",
            "Must be an empty string or null for public purpose interfaces.",
        ],
    ),
    "ipam_address": SpecField(
        type=FieldType.string,
        description=[
            "This Network Interface’s private IP address in Classless "
            "Inter-Domain Routing (CIDR) notation."
        ],
    ),
    "ip_ranges": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=[
            "Packets to these CIDR ranges are routed to the VPC network interface. (VPC only)"
        ],
    ),
}


linode_instance_config_spec = {
    "comments": SpecField(
        type=FieldType.string,
        editable=True,
        description=["Arbitrary User comments on this Config."],
    ),
    "devices": SpecField(
        type=FieldType.dict,
        required=True,
        suboptions=linode_instance_devices_spec,
        description=["The devices to map to this configuration."],
    ),
    "helpers": SpecField(
        type=FieldType.dict,
        suboptions=linode_instance_helpers_spec,
        description=["Helpers enabled when booting to this Linode Config."],
    ),
    "kernel": SpecField(
        type=FieldType.string,
        editable=True,
        description=[
            'A Kernel ID to boot a Linode with. Defaults to "linode/latest-64bit".'
        ],
    ),
    "label": SpecField(
        type=FieldType.string,
        required=True,
        description=["The label to assign to this config."],
    ),
    "memory_limit": SpecField(
        type=FieldType.integer,
        editable=True,
        description=["Defaults to the total RAM of the Linode."],
    ),
    "root_device": SpecField(
        type=FieldType.string,
        editable=True,
        description=["The root device to boot."],
    ),
    "run_level": SpecField(
        type=FieldType.string,
        editable=True,
        description=["Defines the state of your Linode after booting."],
    ),
    "virt_mode": SpecField(
        type=FieldType.string,
        editable=True,
        description=["Controls the virtualization mode."],
        choices=["paravirt", "fullvirt"],
    ),
    "interfaces": SpecField(
        type=FieldType.list,
        element_type=FieldType.dict,
        suboptions=linode_instance_interface_spec,
        editable=True,
        description=[
            "A list of network interfaces to apply to the Linode.",
            "See the [Linode API documentation]"
            "(https://techdocs.akamai.com/linode-api/reference/post-add-linode-config).",
        ],
    ),
}

spec_additional_ipv4 = {
    "public": SpecField(
        type=FieldType.bool,
        description="Whether the allocated IPv4 address should be public or private.",
        required=True,
    )
}

linode_instance_placement_group_spec = {
    "id": SpecField(
        type=FieldType.integer,
        description="The id of the placement group.",
        required=True,
    ),
    "compliant_only": SpecField(
        type=FieldType.bool,
        description="Whether the newly added/migrated/resized linode "
        "must be compliant for flexible placement groups.",
        default=False,
    ),
}

linode_instance_alerts_spec = {
    "network_in": SpecField(
        type=FieldType.integer,
        editable=True,
        description=[
            "The amount of incoming traffic, in Mbit/s, required to trigger an alert. "
            "If the average incoming traffic over two hours exceeds this value, "
            "we'll send you an alert. "
            "If this is set to 0 (zero), the alert is disabled. "
            "Update only. "
        ],
    ),
    "network_out": SpecField(
        type=FieldType.integer,
        editable=True,
        description=[
            "The amount of outbound traffic, in Mbit/s, required to trigger an alert. "
            "If the average outbound traffic over two hours exceeds this value, "
            "we'll send you an alert. "
            "If this is set to 0 (zero), the alert is disabled. "
            "Update only. "
        ],
    ),
    "cpu": SpecField(
        type=FieldType.integer,
        editable=True,
        description=[
            "The percentage of CPU usage required to trigger an alert. "
            "If the average CPU usage over two hours exceeds this value, "
            "we'll send you an alert. If this is set to 0, the alert is disabled. "
            "Update only. "
        ],
    ),
    "transfer_quota": SpecField(
        type=FieldType.integer,
        editable=True,
        description=[
            "The percentage of network transfer that may be used before an alert is triggered. "
            "When this value is exceeded, we'll alert you. "
            "If this is set to 0 (zero), the alert is disabled. "
            "Update only. "
        ],
    ),
    "io": SpecField(
        type=FieldType.integer,
        editable=True,
        description=[
            "The amount of disk IO operation per second required to trigger an alert. "
            "If the average disk IO over two hours exceeds this value, "
            "we'll send you an alert. "
            "If set to 0, this alert is disabled. "
            "Update only. "
        ],
    ),
    "system_alerts": SpecField(
        type=FieldType.list,
        element_type=FieldType.integer,
        editable=True,
        description=[
            "A list of system alerts associated with the current instance. "
            "Note: v4beta only and may not currently be available to all users."
        ],
    ),
    "user_alerts": SpecField(
        type=FieldType.list,
        element_type=FieldType.integer,
        editable=True,
        description=[
            "A list of user alerts associated with the current instance. "
            "Note: v4beta only and may not currently be available to all users."
        ],
    ),
}

linode_instance_spec = {
    "label": SpecField(
        type=FieldType.string,
        description=["The unique label to give this instance."],
    ),
    "type": SpecField(
        type=FieldType.string,
        description=["The Linode Type of the Linode you are creating."],
    ),
    "region": SpecField(
        type=FieldType.string,
        description=[
            "The location to deploy the instance in.",
            "See the [Linode API documentation](https://api.linode.com/v4/regions).",
        ],
    ),
    "image": SpecField(
        type=FieldType.string,
        conflicts_with=["disks", "configs"],
        description=["The image ID to deploy the instance disk from."],
    ),
    "authorized_keys": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=[
            "A list of SSH public key parts to deploy for the root user.",
            "If image is provided, one of root_pass, authorized_keys, or authorized_users",
            "is required.",
        ],
    ),
    "authorized_users": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=[
            "A list of SSH public key parts to deploy for the root user.",
            "If image is provided, one of root_pass, authorized_keys, or authorized_users",
            "is required.",
        ],
    ),
    "maintenance_policy": SpecField(
        type=FieldType.string,
        description=[
            "The slug of the maintenance policy to apply during maintenance.",
        ],
        choices=["linode/migrate", "linode/power_off_on"],
    ),
    "root_pass": SpecField(
        type=FieldType.string,
        no_log=True,
        description=[
            "The password for the root user.",
            "If image is provided, one of root_pass, authorized_keys, or authorized_users",
            "is required.",
        ],
    ),
    "stackscript_id": SpecField(
        type=FieldType.integer,
        description=[
            "The ID of the StackScript to use when creating the instance.",
            "See the [Linode API documentation]"
            "(https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).",
        ],
    ),
    "stackscript_data": SpecField(
        type=FieldType.dict,
        no_log=True,
        description=[
            "An object containing arguments to any User Defined Fields present in "
            "the StackScript used when creating the instance.",
            "Only valid when a stackscript_id is provided.",
            "See the [Linode API documentation]"
            "(https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).",
        ],
    ),
    "firewall_id": SpecField(
        type=FieldType.integer,
        description=[
            "The ID of a Firewall this Linode to assign this Linode to."
        ],
    ),
    "state": SpecField(
        type=FieldType.string,
        description=["The desired state of the target."],
        choices=["present", "absent"],
        required=True,
    ),
    "private_ip": SpecField(
        type=FieldType.bool,
        description=[
            "If true, the created Linode will have private networking enabled."
        ],
    ),
    "group": SpecField(
        type=FieldType.string,
        editable=True,
        description=[
            "The group that the instance should be marked under.",
            "Please note, that group labelling is deprecated but still supported.",
            "The encouraged method for marking instances is to use tags.",
        ],
    ),
    "boot_config_label": SpecField(
        type=FieldType.string,
        description=["The label of the config to boot from."],
    ),
    "configs": SpecField(
        type=FieldType.list,
        element_type=FieldType.dict,
        suboptions=linode_instance_config_spec,
        editable=True,
        conflicts_with=["image", "interfaces"],
        description=[
            "A list of Instance configs to apply to the Linode.",
            "See the [Linode API documentation](https://www.linode.com/docs"
            "/api/linode-instances/#configuration-profile-create).",
        ],
    ),
    "disks": SpecField(
        type=FieldType.list,
        element_type=FieldType.dict,
        suboptions=linode_instance_disk_spec,
        editable=True,
        conflicts_with=["image", "interfaces"],
        description=[
            "A list of Disks to create on the Linode.",
            "See the [Linode API documentation](https://www.linode.com/"
            "docs/api/linode-instances/#disk-create).",
        ],
    ),
    "interfaces": SpecField(
        type=FieldType.list,
        element_type=FieldType.dict,
        suboptions=linode_instance_interface_spec,
        conflicts_with=["disks", "configs"],
        description=[
            "A list of network interfaces to apply to the Linode.",
            "See the [Linode API documentation]"
            + "(https://techdocs.akamai.com/linode-api/reference/post-linode-instance).",
        ],
    ),
    "interface_generation": SpecField(
        type=FieldType.string,
        description=[
            "Specifies the interface type for the Linode.",
            "The default value is determined by the interfaces_for_new_linodes "
            + "setting in the account settings.",
        ],
        choices=["legacy_config", "linode"],
    ),
    "linode_interfaces": SpecField(
        type=FieldType.list,
        element_type=FieldType.dict,
        suboptions=linode_interfaces.SPEC_INTERFACE,
        editable=True,
        description=[
            "A list of Linode interfaces to apply to the Linode.",
            "See the [Linode API documentation]"
            + "(https://techdocs.akamai.com/linode-api/reference/post-linode-interface).",
            "NOTE: To upgrade from config (legacy) interfaces, consider using the "
            "linode.cloud.api_request module to make a request to the "
            "(POST linode/instances/{linode_id}/upgrade-interfaces endpoint).",
        ],
    ),
    "allow_implicit_reboots": SpecField(
        type=FieldType.bool,
        description=[
            "Whether the Linode should be implicitly rebooted during operations "
            "that require a certain power status."
        ],
        default=False,
    ),
    "booted": SpecField(
        type=FieldType.bool,
        description=[
            "Whether the new Instance should be booted.",
            "This will default to True if the Instance is deployed from an Image or Backup.",
        ],
    ),
    "backup_id": SpecField(
        type=FieldType.integer,
        description=[
            "The id of the Backup to restore to the new Instance.",
            'May not be provided if "image" is given.',
        ],
    ),
    "metadata": SpecField(
        type=FieldType.dict,
        suboptions=linode_instance_metadata_spec,
        description=["Fields relating to the Linode Metadata service."],
    ),
    "backups_enabled": SpecField(
        type=FieldType.bool,
        description=["Enroll Instance in Linode Backup service."],
    ),
    "alerts": SpecField(
        type=FieldType.dict,
        editable=True,
        suboptions=linode_instance_alerts_spec,
        description=[
            "Configuration options for alert triggers on this Linode.",
        ],
    ),
    "wait": SpecField(
        type=FieldType.bool,
        default=True,
        description=[
            'Wait for the instance to have status "running" before returning.'
        ],
    ),
    "wait_timeout": SpecField(
        type=FieldType.integer,
        default=1500,
        description=[
            "The amount of time, in seconds, to wait for an instance to "
            'have status "running".'
        ],
    ),
    "additional_ipv4": SpecField(
        type=FieldType.list,
        element_type=FieldType.dict,
        suboptions=spec_additional_ipv4,
        description=["Additional ipv4 addresses to allocate."],
        editable=False,
    ),
    "ipv4": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=[
            "A list of reserved IPv4 addresses to assign to this Linode on creation.",
            "The list must contain exactly one reserved, unassigned IPv4 address.",
            "NOTE: This field is create-only. Changes after creation are ignored.",
        ],
    ),
    "rebooted": SpecField(
        type=FieldType.bool,
        description=[
            "If true, the Linode Instance will be rebooted.",
            "NOTE: The instance will only be rebooted if it was "
            "previously in a running state.",
            "To ensure your Linode will always be rebooted, consider "
            "also setting the `booted` field.",
        ],
        default=False,
    ),
    "migration_type": SpecField(
        type=FieldType.string,
        description=[
            "The type of migration to use for Region and Type migrations."
        ],
        choices=["cold", "warm"],
        default="cold",
    ),
    "auto_disk_resize": SpecField(
        type=FieldType.bool,
        description=[
            "Whether implicitly created disks should be resized during a type change operation."
        ],
        default=False,
    ),
    "tags": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=[
            "An array of tags applied to this object.",
            "Tags are for organizational purposes only.",
        ],
        editable=True,
    ),
    "capabilities": SpecField(
        type=FieldType.list,
        element_type=FieldType.string,
        description=[
            "Read-only. A list of capabilities this compute instance supports.",
        ],
    ),
    "placement_group": SpecField(
        type=FieldType.dict,
        suboptions=linode_instance_placement_group_spec,
        description=["A Placement Group to create this Linode under."],
    ),
    "disk_encryption": SpecField(
        type=FieldType.string,
        description=["The disk encryption status of this Linode."],
        choices=["enabled", "disabled"],
    ),
    "swap_size": SpecField(
        type=FieldType.integer,
        description=[
            "When deploying from an Image, this field is optional, otherwise it is ignored. "
            "This is used to set the swap disk size for the newly-created Linode."
        ],
    ),
    "kernel": SpecField(
        type=FieldType.string,
        description=[
            "The kernel to deploy with when creating a Linode.",
        ],
    ),
    "boot_size": SpecField(
        type=FieldType.integer,
        description=[
            "The size of the boot disk in MB for the newly-created Linode. ",
            "Must be at least 8192 MB.",
        ],
    ),
}

SPECDOC_META = SpecDocMeta(
    description=["Manage Linode Instances, Configs, and Disks."],
    requirements=global_requirements,
    author=global_authors,
    options=linode_instance_spec,
    examples=docs.specdoc_examples,
    return_values={
        "instance": SpecReturnValue(
            description="The instance description in JSON serialized form.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/get-linode-instance",
            type=FieldType.dict,
            sample=docs.result_instance_samples,
        ),
        "configs": SpecReturnValue(
            description="A list of configs tied to this Linode Instance.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/get-linode-config",
            type=FieldType.list,
            sample=docs.result_configs_samples,
        ),
        "disks": SpecReturnValue(
            description="A list of disks tied to this Linode Instance.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/get-linode-disk",
            type=FieldType.list,
            sample=docs.result_disks_samples,
        ),
        "networking": SpecReturnValue(
            description="Networking information about this Linode Instance.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/get-linode-ips",
            type=FieldType.dict,
            sample=docs.result_networking_samples,
        ),
        "linode_interfaces": SpecReturnValue(
            description="A list of Linode interfaces tied to this Linode Instance.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/get-linode-interface",
            type=FieldType.list,
            sample=docs.result_linode_interfaces_samples,
        ),
    },
)

# Fields that can be updated on an existing instance
MUTABLE_FIELDS = {"group", "tags", "maintenance_policy", "alerts"}

linode_instance_config_mutable = {
    "comments",
    "kernel",
    "memory_limit",
    "root_device",
    "run_level",
    "virt_mode",
    "interfaces",
}

DOCUMENTATION = r"""
author:
- Luke Murphy (@decentral1se)
- Charles Kenney (@charliekenney23)
- Phillip Campbell (@phillc)
- Lena Garber (@lbgarber)
- Jacob Riddle (@jriddle)
- Zhiwei Liang (@zliang)
- Ye Chen (@yechen)
- Youjung Kim (@ykim)
- Vinay Shanthegowda (@vshanthe)
- Erik Zilber (@ezilber)
description:
- Manage Linode Instances, Configs, and Disks.
module: instance
notes: []
options:
  additional_ipv4:
    description:
    - Additional ipv4 addresses to allocate.
    elements: dict
    required: false
    suboptions:
      public:
        description:
        - Whether the allocated IPv4 address should be public or private.
        required: true
        type: bool
    type: list
  alerts:
    description:
    - Configuration options for alert triggers on this Linode.
    required: false
    suboptions:
      cpu:
        description:
        - 'The percentage of CPU usage required to trigger an alert. If the average
          CPU usage over two hours exceeds this value, we''ll send you an alert. If
          this is set to 0, the alert is disabled. Update only. '
        required: false
        type: int
      io:
        description:
        - 'The amount of disk IO operation per second required to trigger an alert.
          If the average disk IO over two hours exceeds this value, we''ll send you
          an alert. If set to 0, this alert is disabled. Update only. '
        required: false
        type: int
      network_in:
        description:
        - 'The amount of incoming traffic, in Mbit/s, required to trigger an alert.
          If the average incoming traffic over two hours exceeds this value, we''ll
          send you an alert. If this is set to 0 (zero), the alert is disabled. Update
          only. '
        required: false
        type: int
      network_out:
        description:
        - 'The amount of outbound traffic, in Mbit/s, required to trigger an alert.
          If the average outbound traffic over two hours exceeds this value, we''ll
          send you an alert. If this is set to 0 (zero), the alert is disabled. Update
          only. '
        required: false
        type: int
      system_alerts:
        description:
        - 'A list of system alerts associated with the current instance. Note: v4beta
          only and may not currently be available to all users.'
        elements: int
        required: false
        type: list
      transfer_quota:
        description:
        - 'The percentage of network transfer that may be used before an alert is
          triggered. When this value is exceeded, we''ll alert you. If this is set
          to 0 (zero), the alert is disabled. Update only. '
        required: false
        type: int
      user_alerts:
        description:
        - 'A list of user alerts associated with the current instance. Note: v4beta
          only and may not currently be available to all users.'
        elements: int
        required: false
        type: list
    type: dict
  allow_implicit_reboots:
    default: false
    description:
    - Whether the Linode should be implicitly rebooted during operations that require
      a certain power status.
    required: false
    type: bool
  authorized_keys:
    description:
    - A list of SSH public key parts to deploy for the root user.
    - If image is provided, one of root_pass, authorized_keys, or authorized_users
    - is required.
    elements: str
    required: false
    type: list
  authorized_users:
    description:
    - A list of SSH public key parts to deploy for the root user.
    - If image is provided, one of root_pass, authorized_keys, or authorized_users
    - is required.
    elements: str
    required: false
    type: list
  auto_disk_resize:
    default: false
    description:
    - Whether implicitly created disks should be resized during a type change operation.
    required: false
    type: bool
  backup_id:
    description:
    - The id of the Backup to restore to the new Instance.
    - May not be provided if "image" is given.
    required: false
    type: int
  backups_enabled:
    description:
    - Enroll Instance in Linode Backup service.
    required: false
    type: bool
  boot_config_label:
    description:
    - The label of the config to boot from.
    required: false
    type: str
  boot_size:
    description:
    - 'The size of the boot disk in MB for the newly-created Linode. '
    - Must be at least 8192 MB.
    required: false
    type: int
  booted:
    description:
    - Whether the new Instance should be booted.
    - This will default to True if the Instance is deployed from an Image or Backup.
    required: false
    type: bool
  capabilities:
    description:
    - Read-only. A list of capabilities this compute instance supports.
    elements: str
    required: false
    type: list
  configs:
    description:
    - A list of Instance configs to apply to the Linode.
    - See the [Linode API documentation](https://www.linode.com/docs/api/linode-instances/#configuration-profile-create).
    elements: dict
    required: false
    suboptions:
      comments:
        description:
        - Arbitrary User comments on this Config.
        required: false
        type: str
      devices:
        description:
        - The devices to map to this configuration.
        required: true
        suboptions:
          sda:
            description:
            - The device to be mapped to /dev/sda
            required: false
            suboptions:
              disk_id:
                description: &id001
                - The ID of the disk to attach to this Linode.
                required: false
                type: int
              disk_label:
                description: &id002
                - The label of the disk to attach to this Linode.
                required: false
                type: str
              volume_id:
                description: &id003
                - The ID of the volume to attach to this Linode.
                required: false
                type: int
            type: dict
          sdaa:
            description:
            - The device to be mapped to /dev/sdaa
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdab:
            description:
            - The device to be mapped to /dev/sdab
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdac:
            description:
            - The device to be mapped to /dev/sdac
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdad:
            description:
            - The device to be mapped to /dev/sdad
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdae:
            description:
            - The device to be mapped to /dev/sdae
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdaf:
            description:
            - The device to be mapped to /dev/sdaf
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdag:
            description:
            - The device to be mapped to /dev/sdag
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdah:
            description:
            - The device to be mapped to /dev/sdah
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdai:
            description:
            - The device to be mapped to /dev/sdai
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdaj:
            description:
            - The device to be mapped to /dev/sdaj
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdak:
            description:
            - The device to be mapped to /dev/sdak
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdal:
            description:
            - The device to be mapped to /dev/sdal
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdam:
            description:
            - The device to be mapped to /dev/sdam
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdan:
            description:
            - The device to be mapped to /dev/sdan
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdao:
            description:
            - The device to be mapped to /dev/sdao
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdap:
            description:
            - The device to be mapped to /dev/sdap
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdaq:
            description:
            - The device to be mapped to /dev/sdaq
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdar:
            description:
            - The device to be mapped to /dev/sdar
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdas:
            description:
            - The device to be mapped to /dev/sdas
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdat:
            description:
            - The device to be mapped to /dev/sdat
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdau:
            description:
            - The device to be mapped to /dev/sdau
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdav:
            description:
            - The device to be mapped to /dev/sdav
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdaw:
            description:
            - The device to be mapped to /dev/sdaw
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdax:
            description:
            - The device to be mapped to /dev/sdax
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sday:
            description:
            - The device to be mapped to /dev/sday
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdaz:
            description:
            - The device to be mapped to /dev/sdaz
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdb:
            description:
            - The device to be mapped to /dev/sdb
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdba:
            description:
            - The device to be mapped to /dev/sdba
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbb:
            description:
            - The device to be mapped to /dev/sdbb
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbc:
            description:
            - The device to be mapped to /dev/sdbc
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbd:
            description:
            - The device to be mapped to /dev/sdbd
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbe:
            description:
            - The device to be mapped to /dev/sdbe
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbf:
            description:
            - The device to be mapped to /dev/sdbf
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbg:
            description:
            - The device to be mapped to /dev/sdbg
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbh:
            description:
            - The device to be mapped to /dev/sdbh
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbi:
            description:
            - The device to be mapped to /dev/sdbi
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbj:
            description:
            - The device to be mapped to /dev/sdbj
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbk:
            description:
            - The device to be mapped to /dev/sdbk
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdbl:
            description:
            - The device to be mapped to /dev/sdbl
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdc:
            description:
            - The device to be mapped to /dev/sdc
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdd:
            description:
            - The device to be mapped to /dev/sdd
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sde:
            description:
            - The device to be mapped to /dev/sde
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdf:
            description:
            - The device to be mapped to /dev/sdf
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdg:
            description:
            - The device to be mapped to /dev/sdg
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdh:
            description:
            - The device to be mapped to /dev/sdh
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdi:
            description:
            - The device to be mapped to /dev/sdi
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdj:
            description:
            - The device to be mapped to /dev/sdj
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdk:
            description:
            - The device to be mapped to /dev/sdk
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdl:
            description:
            - The device to be mapped to /dev/sdl
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdm:
            description:
            - The device to be mapped to /dev/sdm
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdn:
            description:
            - The device to be mapped to /dev/sdn
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdo:
            description:
            - The device to be mapped to /dev/sdo
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdp:
            description:
            - The device to be mapped to /dev/sdp
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdq:
            description:
            - The device to be mapped to /dev/sdq
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdr:
            description:
            - The device to be mapped to /dev/sdr
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sds:
            description:
            - The device to be mapped to /dev/sds
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdt:
            description:
            - The device to be mapped to /dev/sdt
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdu:
            description:
            - The device to be mapped to /dev/sdu
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdv:
            description:
            - The device to be mapped to /dev/sdv
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdw:
            description:
            - The device to be mapped to /dev/sdw
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdx:
            description:
            - The device to be mapped to /dev/sdx
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdy:
            description:
            - The device to be mapped to /dev/sdy
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
          sdz:
            description:
            - The device to be mapped to /dev/sdz
            required: false
            suboptions:
              disk_id:
                description: *id001
                required: false
                type: int
              disk_label:
                description: *id002
                required: false
                type: str
              volume_id:
                description: *id003
                required: false
                type: int
            type: dict
        type: dict
      helpers:
        description:
        - Helpers enabled when booting to this Linode Config.
        required: false
        suboptions:
          devtmpfs_automount:
            description:
            - Populates the /dev directory early during boot without udev.
            required: false
            type: bool
          distro:
            description:
            - Helps maintain correct inittab/upstart console device.
            required: false
            type: bool
          modules_dep:
            description:
            - Creates a modules dependency file for the Kernel you run.
            required: false
            type: bool
          network:
            description:
            - Automatically configures static networking.
            required: false
            type: bool
          updatedb_disabled:
            description:
            - Disables updatedb cron job to avoid disk thrashing.
            required: false
            type: bool
        type: dict
      interfaces:
        description:
        - A list of network interfaces to apply to the Linode.
        - See the [Linode API documentation](https://techdocs.akamai.com/linode-api/reference/post-add-linode-config).
        elements: dict
        required: false
        suboptions:
          ip_ranges:
            description: &id004
            - Packets to these CIDR ranges are routed to the VPC network interface.
              (VPC only)
            elements: str
            required: false
            type: list
          ipam_address:
            description: &id005
            - "This Network Interface\u2019s private IP address in Classless Inter-Domain\
              \ Routing (CIDR) notation."
            required: false
            type: str
          ipv4:
            description: &id006
            - The IPv4 configuration for this interface. (VPC only)
            required: false
            suboptions:
              nat_1_1:
                description: &id007
                - The public IPv4 address assigned to the Linode will be 1:1 with
                  the VPC IPv4 address.
                required: false
                type: str
              vpc:
                description: &id008
                - The IP from the VPC subnet to use for this interface.
                required: false
                type: str
            type: dict
          ipv6:
            description: &id009
            - The IPv6 configuration for this interface. (VPC only)
            - 'NOTE: IPv6 VPCs may not currently be available to all users.'
            required: false
            suboptions:
              is_public:
                description: &id010
                - If true, connections from the interface to IPv6 addresses outside
                  the VPC, and connections from IPv6 addresses outside the VPC to
                  the interface will be permitted.
                required: false
                type: bool
              ranges:
                description: &id011
                - An array of SLAAC prefixes to use for this interface.
                elements: dict
                required: false
                suboptions:
                  range:
                    description: &id012
                    - A prefix to add to this interface, or `auto` for a new IPv6
                      prefix to be automatically allocated.
                    required: false
                    type: str
                type: list
              slaac:
                description: &id013
                - An array of SLAAC prefixes to use for this interface.
                elements: dict
                required: false
                suboptions:
                  range:
                    description: &id014
                    - A SLAAC prefix to add to this interface, or `auto` for a new
                      IPv6 prefix to be automatically allocated.
                    required: false
                    type: str
                type: list
            type: dict
          label:
            description: &id015
            - The name of this interface.
            - Required for vlan purpose interfaces.
            - Must be an empty string or null for public purpose interfaces.
            required: false
            type: str
          primary:
            default: false
            description: &id016
            - Whether this is a primary interface
            required: false
            type: bool
          purpose:
            choices: &id017
            - public
            - vlan
            - vpc
            description: &id018
            - The type of interface.
            required: true
            type: str
          subnet_id:
            description: &id019
            - The ID of the VPC subnet to assign this interface to.
            required: false
            type: int
        type: list
      kernel:
        description:
        - A Kernel ID to boot a Linode with. Defaults to "linode/latest-64bit".
        required: false
        type: str
      label:
        description:
        - The label to assign to this config.
        required: true
        type: str
      memory_limit:
        description:
        - Defaults to the total RAM of the Linode.
        required: false
        type: int
      root_device:
        description:
        - The root device to boot.
        required: false
        type: str
      run_level:
        description:
        - Defines the state of your Linode after booting.
        required: false
        type: str
      virt_mode:
        choices:
        - paravirt
        - fullvirt
        description:
        - Controls the virtualization mode.
        required: false
        type: str
    type: list
  disk_encryption:
    choices:
    - enabled
    - disabled
    description:
    - The disk encryption status of this Linode.
    required: false
    type: str
  disks:
    description:
    - A list of Disks to create on the Linode.
    - See the [Linode API documentation](https://www.linode.com/docs/api/linode-instances/#disk-create).
    elements: dict
    required: false
    suboptions:
      authorized_keys:
        description:
        - A list of SSH public key parts to deploy for the root user.
        elements: str
        required: false
        type: list
      authorized_users:
        description:
        - A list of usernames.
        elements: str
        required: false
        type: list
      disk_encryption:
        choices:
        - enabled
        - disabled
        description:
        - '**READ ONLY** The disk encryption status of this disk. This value is set
          at the Linode level.'
        required: false
        type: str
      filesystem:
        description:
        - The filesystem to create this disk with.
        required: false
        type: str
      image:
        description:
        - An Image ID to deploy the Disk from.
        required: false
        type: str
      label:
        description:
        - The label to give this Disk.
        required: true
        type: str
      root_pass:
        description:
        - "The root user\u2019s password on the newly-created Linode."
        required: false
        type: str
      size:
        description:
        - The size of the Disk in MB.
        required: true
        type: int
      stackscript_data:
        description:
        - An object containing arguments to any User Defined Fields present in the
          StackScript used when creating the instance.
        - Only valid when a stackscript_id is provided.
        - See the [Linode API documentation](https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).
        required: false
        type: dict
      stackscript_id:
        description:
        - The ID of the StackScript to use when creating the instance.
        - See the [Linode API documentation](https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).
        required: false
        type: int
    type: list
  firewall_id:
    description:
    - The ID of a Firewall this Linode to assign this Linode to.
    required: false
    type: int
  group:
    description:
    - The group that the instance should be marked under.
    - Please note, that group labelling is deprecated but still supported.
    - The encouraged method for marking instances is to use tags.
    required: false
    type: str
  image:
    description:
    - The image ID to deploy the instance disk from.
    required: false
    type: str
  interface_generation:
    choices:
    - legacy_config
    - linode
    description:
    - Specifies the interface type for the Linode.
    - The default value is determined by the interfaces_for_new_linodes setting in
      the account settings.
    required: false
    type: str
  interfaces:
    description:
    - A list of network interfaces to apply to the Linode.
    - See the [Linode API documentation](https://techdocs.akamai.com/linode-api/reference/post-linode-instance).
    elements: dict
    required: false
    suboptions:
      ip_ranges:
        description: *id004
        elements: str
        required: false
        type: list
      ipam_address:
        description: *id005
        required: false
        type: str
      ipv4:
        description: *id006
        required: false
        suboptions:
          nat_1_1:
            description: *id007
            required: false
            type: str
          vpc:
            description: *id008
            required: false
            type: str
        type: dict
      ipv6:
        description: *id009
        required: false
        suboptions:
          is_public:
            description: *id010
            required: false
            type: bool
          ranges:
            description: *id011
            elements: dict
            required: false
            suboptions:
              range:
                description: *id012
                required: false
                type: str
            type: list
          slaac:
            description: *id013
            elements: dict
            required: false
            suboptions:
              range:
                description: *id014
                required: false
                type: str
            type: list
        type: dict
      label:
        description: *id015
        required: false
        type: str
      primary:
        default: false
        description: *id016
        required: false
        type: bool
      purpose:
        choices: *id017
        description: *id018
        required: true
        type: str
      subnet_id:
        description: *id019
        required: false
        type: int
    type: list
  ipv4:
    description:
    - A list of reserved IPv4 addresses to assign to this Linode on creation.
    - The list must contain exactly one reserved, unassigned IPv4 address.
    - 'NOTE: This field is create-only. Changes after creation are ignored.'
    elements: str
    required: false
    type: list
  kernel:
    description:
    - The kernel to deploy with when creating a Linode.
    required: false
    type: str
  label:
    description:
    - The unique label to give this instance.
    required: false
    type: str
  linode_interfaces:
    description:
    - A list of Linode interfaces to apply to the Linode.
    - See the [Linode API documentation](https://techdocs.akamai.com/linode-api/reference/post-linode-interface).
    - 'NOTE: To upgrade from config (legacy) interfaces, consider using the linode.cloud.api_request
      module to make a request to the (POST linode/instances/{linode_id}/upgrade-interfaces
      endpoint).'
    elements: dict
    required: false
    suboptions:
      default_route:
        description:
        - Indicates if the interface serves as the default route when multiple interfaces
          are eligible for this role.
        required: false
        suboptions:
          ipv4:
            description:
            - If set to true, the interface is used for the IPv4 default_route.
            - Only one interface per Linode can be set as the IPv4 default route.
            required: false
            type: bool
          ipv6:
            description:
            - If set to true, the interface is used for the IPv6 default_route.
            - Only one interface per Linode can be set as the IPv6 default route.
            required: false
            type: bool
        type: dict
      firewall_id:
        description:
        - The enabled firewall to secure a VPC or public interface.
        required: false
        type: int
      public:
        description:
        - Defines a Linode public interface.
        - Any other type must either be omitted or set to null.
        required: false
        suboptions:
          ipv4:
            description:
            - IPv4 address settings for this public interface.
            - If omitted, a public IPv4 address is automatically allocated.
            required: false
            suboptions:
              addresses:
                description:
                - List of IPv4 addresses to assign to this interface.Setting to auto
                  allocates a public IPv4 address.
                elements: dict
                required: false
                suboptions:
                  address:
                    default: auto
                    description:
                    - The public IPv4 address to assign to this interface.
                    required: false
                    type: str
                  primary:
                    default: false
                    description:
                    - Configures the source address for routes within the Linode on
                      the corresponding network interface.
                    required: false
                    type: bool
                type: list
            type: dict
          ipv6:
            description:
            - IPv6 address ranges to assign to this interface.
            - If omitted, no ranges are assigned.
            required: false
            suboptions:
              ranges:
                description:
                - IPv6 address ranges to assign to this interface.
                elements: dict
                required: false
                suboptions:
                  range:
                    description:
                    - Your assigned IPv6 range in CIDR notation (2001:0db8::1/64)
                      or prefix (/64).
                    required: true
                    type: str
                type: list
            type: dict
        type: dict
      vlan:
        description:
        - VLAN interface settings.
        - A Linode can have up to three VLAN interfaces, with a unique vlan_label
          for each.
        required: false
        suboptions:
          ipam_address:
            description:
            - This VLAN interface's private IPv4 address in classless inter-domain
              routing (CIDR) notation.
            required: false
            type: str
          vlan_label:
            description:
            - The VLAN's unique label.VLAN interfaces on the same Linode must have
              a unique vlan_label.
            required: false
            type: str
        type: dict
      vpc:
        description:
        - VPC interface settings.
        - A Linode can have one VPC interface.
        - The maximum number of interfaces allowed on a Linode is three.
        required: false
        suboptions:
          ipv4:
            description:
            - Interfaces can be configured with IPv4 addresses or ranges
            required: false
            suboptions:
              addresses:
                description:
                - ''
                elements: dict
                required: false
                suboptions:
                  address:
                    default: auto
                    description:
                    - Specifies which IPv4 address to use in the VPC subnet.
                    required: false
                    type: str
                  nat_1_1_address:
                    description:
                    - The 1:1 NAT IPv4 address used to associate a public IPv4 address
                      with the interface's VPC subnet IPv4 address.
                    required: false
                    type: str
                  primary:
                    default: false
                    description:
                    - This IPv4 primary address is used to configure the source address
                      for routes within the Linode on the corresponding network interface.
                    required: false
                    type: bool
                type: list
              ranges:
                description:
                - A list of VPC IPv4 ranges.
                elements: dict
                required: false
                suboptions:
                  range:
                    description:
                    - CIDR notation of a range (1.2.3.4/24) or prefix only (/24).
                    required: false
                    type: str
                type: list
            type: dict
          ipv6:
            description:
            - Interfaces can be configured with IPv6 addresses or ranges.
            required: false
            suboptions:
              is_public:
                description:
                - Indicates whether the IPv6 configuration on the Linode interface
                  is public.
                required: false
                type: bool
              ranges:
                description:
                - Defines additional IPv6 network ranges.
                elements: dict
                required: false
                suboptions:
                  range:
                    default: auto
                    description:
                    - The IPv6 network range in CIDR notation.
                    required: false
                    type: str
                type: list
              slaac:
                description:
                - Defines IPv6 SLAAC address ranges.
                elements: dict
                required: false
                suboptions:
                  range:
                    default: auto
                    description:
                    - The IPv6 network range in CIDR notation.
                    required: false
                    type: str
                type: list
            type: dict
          subnet_id:
            description:
            - "The VPC subnet identifier for this interface.Your subnet\u2019s VPC\
              \ must be in the same data center (region) as the Linode."
            required: false
            type: int
        type: dict
    type: list
  maintenance_policy:
    choices:
    - linode/migrate
    - linode/power_off_on
    description:
    - The slug of the maintenance policy to apply during maintenance.
    required: false
    type: str
  metadata:
    description:
    - Fields relating to the Linode Metadata service.
    required: false
    suboptions:
      user_data:
        description:
        - The user-defined data to supply for the Linode through the Metadata service.
        required: false
        type: str
      user_data_encoded:
        default: false
        description:
        - Whether the user_data field content is already encoded in Base64.
        required: false
        type: bool
    type: dict
  migration_type:
    choices:
    - cold
    - warm
    default: cold
    description:
    - The type of migration to use for Region and Type migrations.
    required: false
    type: str
  placement_group:
    description:
    - A Placement Group to create this Linode under.
    required: false
    suboptions:
      compliant_only:
        default: false
        description:
        - Whether the newly added/migrated/resized linode must be compliant for flexible
          placement groups.
        required: false
        type: bool
      id:
        description:
        - The id of the placement group.
        required: true
        type: int
    type: dict
  private_ip:
    description:
    - If true, the created Linode will have private networking enabled.
    required: false
    type: bool
  rebooted:
    default: false
    description:
    - If true, the Linode Instance will be rebooted.
    - 'NOTE: The instance will only be rebooted if it was previously in a running
      state.'
    - To ensure your Linode will always be rebooted, consider also setting the `booted`
      field.
    required: false
    type: bool
  region:
    description:
    - The location to deploy the instance in.
    - See the [Linode API documentation](https://api.linode.com/v4/regions).
    required: false
    type: str
  root_pass:
    description:
    - The password for the root user.
    - If image is provided, one of root_pass, authorized_keys, or authorized_users
    - is required.
    required: false
    type: str
  stackscript_data:
    description:
    - An object containing arguments to any User Defined Fields present in the StackScript
      used when creating the instance.
    - Only valid when a stackscript_id is provided.
    - See the [Linode API documentation](https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).
    required: false
    type: dict
  stackscript_id:
    description:
    - The ID of the StackScript to use when creating the instance.
    - See the [Linode API documentation](https://techdocs.akamai.com/linode-api/reference/get-stack-scripts).
    required: false
    type: int
  state:
    choices:
    - present
    - absent
    description:
    - The desired state of the target.
    required: true
    type: str
  swap_size:
    description:
    - When deploying from an Image, this field is optional, otherwise it is ignored.
      This is used to set the swap disk size for the newly-created Linode.
    required: false
    type: int
  tags:
    description:
    - An array of tags applied to this object.
    - Tags are for organizational purposes only.
    elements: str
    required: false
    type: list
  type:
    description:
    - The Linode Type of the Linode you are creating.
    required: false
    type: str
  wait:
    default: true
    description:
    - Wait for the instance to have status "running" before returning.
    required: false
    type: bool
  wait_timeout:
    default: 1500
    description:
    - The amount of time, in seconds, to wait for an instance to have status "running".
    required: false
    type: int
requirements:
- python >= 3
short_description: Manage Linode Instances, Configs, and Disks.
"""
EXAMPLES = r"""
- name: Create a new Linode instance.
  linode.cloud.instance:
    label: my-linode
    type: g6-nanode-1
    region: us-east
    image: linode/ubuntu22.04
    root_pass: verysecurepassword!!!
    private_ip: false
    authorized_keys:
    - ssh-rsa ...
    stackscript_id: 1337
    stackscript_data:
      variable: value
    tags:
    - env=prod
    boot_size: 8192
    kernel: linode/latest-64bit
    state: present
- name: Create a new Linode instance with an additional public IPv4 address.
  linode.cloud.instance:
    label: my-linode
    type: g6-nanode-1
    region: us-east
    image: linode/ubuntu22.04
    root_pass: verysecurepassword!!!
    private_ip: false
    authorized_keys:
    - ssh-rsa ...
    stackscript_id: 1337
    stackscript_data:
      variable: value
    tags:
    - env=prod
    additional_ipv4:
    - public: true
    state: present
- name: Create a Linode Instance with a reserved IPv4 address.
  linode.cloud.instance:
    label: my-linode
    type: g6-nanode-1
    region: us-east
    image: linode/ubuntu22.04
    root_pass: verysecurepassword!!!
    ipv4:
    - 192.0.2.141
    state: present
- name: Create a Linode Instance with explicit configs and disks.
  linode.cloud.instance:
    label: my-complex-instance
    region: us-southeast
    type: g6-standard-1
    booted: true
    boot_config_label: boot-config
    state: present
    disks:
    - label: boot
      image: linode/ubuntu22.04
      size: 3000
      root_pass: ans1ble-test!
    - label: swap
      filesystem: swap
      size: 512
    configs:
    - label: boot-config
      root_device: /dev/sda
      devices:
        sda:
          disk_label: boot
        sdb:
          disk_label: swap
      state: present
- name: Create a Linode Instance with custom user data.
  linode.cloud.instance:
    label: my-metadata-instance
    region: us-southeast
    type: g6-standard-1
    image: linode/ubuntu22.04
    root_pass: verysecurepassword!!!
    metadata:
      user_data: myuserdata
    state: present
- name: Create a new Linode instance under a placement group.
  linode.cloud.instance:
    label: my-linode
    type: g6-nanode-1
    region: us-east
    placement_group:
      id: 123
      compliant_only: false
    state: present
- name: Create a new Linode instance with explicit public and VPC Linode interfaces.
  linode.cloud.instance:
    label: my-linode
    type: g6-nanode-1
    region: us-mia
    image: linode/ubuntu24.04
    authorized_keys:
    - ssh-rsa ...
    interface_generation: linode
    linode_interfaces:
    - default_route:
        ipv6: true
        ipv4: true
      firewall_id: null
      public:
        ipv4:
          addresses:
          - address: auto
            primary: true
        ipv6:
          ranges:
          - range: /64
    - firewall_id: 12345
      vpc:
        subnet_id: 456
        ipv4:
          addresses:
          - address: auto
            nat_1_1_address: auto
            primary: true
          ranges:
          - range: /32
    state: present
- name: Create a Linode Instance with a public VPC interface, assigning one IPv6 SLAAC
    prefix and one additional IPv6 range.
  linode.cloud.instance:
    label: my-vpc-ipv6-instance
    region: us-mia
    type: g6-nanode-1
    image: linode/alpine3.21
    booted: true
    interface_generation: linode
    linode_interfaces:
    - default_route:
        ipv4: true
        ipv6: true
      firewall_id: 12345
      vpc:
        subnet_id: 456
        ipv6:
          is_public: true
          slaac:
          - range: auto
          ranges:
          - range: auto
    state: present
- name: Create a Linode Instance with a legacy VPC interface assigning a specific
    VPC subnet IPv4 address and a NAT 1-1 mapping to its public IPv4 address.
  linode.cloud.instance:
    label: my-vpc-instance
    region: us-mia
    type: g6-nanode-1
    image: linode/alpine3.21
    booted: true
    interface_generation: legacy_config
    interfaces:
    - purpose: vpc
      primary: true
      subnet_id: '{{ create_subnet.subnet.id }}'
      ipv4:
        vpc: 10.0.0.10
        nat_1_1: any
    state: present
- name: Create a Linode Instance with a legacy public VPC interface, assigning one
    IPv6 SLAAC prefix and one additional IPv6 range.
  linode.cloud.instance:
    label: my-vpc-ipv6-instance
    region: us-mia
    type: g6-nanode-1
    image: linode/alpine3.21
    booted: true
    interface_generation: legacy_config
    interfaces:
    - purpose: vpc
      subnet_id: '{{ create_subnet.subnet.id }}'
      ipv6:
        is_public: true
        slaac:
        - range: auto
        ranges:
        - range: auto
    state: present
- name: Delete a Linode instance.
  linode.cloud.instance:
    label: my-linode
    state: absent
"""
RETURN = r"""
configs:
  description: A list of configs tied to this Linode Instance.
  returned: always
  sample:
  - - comments: This is my main Config
      devices:
        sda:
          disk_id: 124458
          volume_id: null
        sdb:
          disk_id: 124458
          volume_id: null
        sdc:
          disk_id: 124458
          volume_id: null
        sdd:
          disk_id: 124458
          volume_id: null
        sde:
          disk_id: 124458
          volume_id: null
        sdf:
          disk_id: 124458
          volume_id: null
        sdg:
          disk_id: 124458
          volume_id: null
        sdh:
          disk_id: 124458
          volume_id: null
      helpers:
        devtmpfs_automount: false
        distro: true
        modules_dep: true
        network: true
        updatedb_disabled: true
      id: 23456
      interfaces:
      - ipam_address: 10.0.0.1/24
        label: example-interface
        purpose: vlan
      - ip_ranges: null
        ipam_address: null
        ipv4: null
        ipv6:
          is_public: null
          ranges:
          - range: auto
          slaac:
          - range: auto
        label: null
        primary: false
        purpose: vpc
        subnet_id: 271176
      kernel: linode/latest-64bit
      label: My Config
      memory_limit: 2048
      root_device: /dev/sda
      run_level: default
      virt_mode: paravirt
  type: list
disks:
  description: A list of disks tied to this Linode Instance.
  returned: always
  sample:
  - - created: '2018-01-01T00:01:01'
      disk_encryption: enabled
      filesystem: ext4
      id: 25674
      label: Debian 9 Disk
      size: 48640
      status: ready
      updated: '2018-01-01T00:01:01'
  type: list
instance:
  description: The instance description in JSON serialized form.
  returned: always
  sample:
  - alerts:
      cpu: 180
      io: 10000
      network_in: 10
      network_out: 10
      transfer_quota: 80
    backups:
      enabled: true
      last_successful: '2018-01-01T00:01:01'
      schedule:
        day: Saturday
        window: W22
    created: '2018-01-01T00:01:01'
    disk_encryption: enabled
    group: Linode-Group
    has_user_data: true
    hypervisor: kvm
    id: 123
    image: linode/debian11
    ipv4:
    - 203.0.113.1
    - 192.0.2.1
    ipv6: c001:d00d::1337/128
    label: linode123
    lke_cluster_id: null
    locks: []
    maintenance_policy: linode/migrate
    placement_group:
      id: 123
      label: test
      placement_group_policy: strict
      placement_group_type: anti_affinity:local
    region: us-east
    specs:
      disk: 81920
      memory: 4096
      transfer: 4000
      vcpus: 2
    status: running
    tags:
    - example tag
    - another example
    type: g6-standard-1
    updated: '2018-01-01T00:01:01'
    watchdog_enabled: true
  type: dict
linode_interfaces:
  description: A list of Linode interfaces tied to this Linode Instance.
  returned: always
  sample:
  - created: '2025-01-01T00:01:01'
    default_route:
      ipv4: true
      ipv6: true
    id: 1234
    mac_address: 22:00:AB:CD:EF:01
    public:
      ipv4:
        addresses:
        - address: 172.30.0.50
          primary: true
        shared:
        - address: 172.30.0.51
          linode_id: 12345
      ipv6:
        ranges:
        - range: 2600:3c09:e001:59::/64
          route_target: 2600:3c09::ff:feab:cdef
        - range: 2600:3c09:e001:5a::/64
          route_target: 2600:3c09::ff:feab:cdef
        shared:
        - range: 2600:3c09:e001:2a::/64
          route_target: null
        slaac:
        - address: 2600:3c09::ff:feab:cdef
          prefix: 64
    updated: '2025-01-01T00:01:01'
    version: 1
    vlan: null
    vpc: null
  - created: '2025-01-01T00:01:01'
    default_route: {}
    id: 1234
    mac_address: 22:00:AB:CD:EF:01
    public: null
    updated: '2025-01-01T00:01:01'
    version: 1
    vlan:
      ipam_address: 10.0.0.1/24
      vlan_label: my-vlan
    vpc: null
  - created: '2025-01-01T00:01:01'
    default_route:
      ipv4: true
      ipv6: true
    id: 1234
    mac_address: 22:00:AB:CD:EF:01
    public: null
    updated: '2025-01-01T00:02:01'
    version: 1
    vlan: null
    vpc:
      ipv4:
        addresses:
        - address: 192.168.22.3
          primary: true
        ranges:
        - range: 192.168.22.16/28
        - range: 192.168.22.32/28
      ipv6:
        is_public: false
        ranges:
        - range: 2600:3c13:e405:2::/64
        - range: 2600:3c13:e405:3::/64
        slaac:
        - address: 2600:3c13:e405:1:2000:71ff:fea5:7f5b
          range: 2600:3c13:e405:1::/64
      subnet_id: 1234
      vpc_id: 1234
  type: list
networking:
  description: Networking information about this Linode Instance.
  returned: always
  sample:
  - ipv4:
      private:
      - address: 192.168.133.234
        gateway: null
        linode_id: 123
        prefix: 17
        public: false
        rdns: null
        region: us-east
        subnet_mask: 255.255.128.0
        type: ipv4
      public:
      - address: 97.107.143.141
        gateway: 97.107.143.1
        linode_id: 123
        prefix: 24
        public: true
        rdns: test.example.org
        region: us-east
        subnet_mask: 255.255.255.0
        type: ipv4
      reserved:
      - address: 97.107.143.141
        gateway: 97.107.143.1
        linode_id: 123
        prefix: 24
        public: true
        rdns: test.example.org
        region: us-east
        subnet_mask: 255.255.255.0
        type: ipv4
      shared:
      - address: 97.107.143.141
        gateway: 97.107.143.1
        linode_id: 123
        prefix: 24
        public: true
        rdns: test.example.org
        region: us-east
        subnet_mask: 255.255.255.0
        type: ipv4
      vpc:
      - active: true
        address: 10.0.0.2
        address_range: null
        config_id: 12345
        database_id: null
        gateway: 10.0.0.1
        interface_id: 12345
        linode_id: 12345
        nat_1_1: null
        nodebalancer_id: null
        prefix: 24
        region: us-example-1
        subnet_id: 12345
        subnet_mask: 255.255.255.0
        vpc_id: 12345
    ipv6:
      global:
        prefix: 124
        range: 2600:3c01::2:5000:0
        region: us-east
        route_target: 2600:3c01::2:5000:f
      link_local:
        address: fe80::f03c:91ff:fe24:3a2f
        gateway: fe80::1
        linode_id: 123
        prefix: 64
        public: false
        rdns: null
        region: us-east
        subnet_mask: ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff
        type: ipv6
      slaac:
        address: 2600:3c03::f03c:91ff:fe24:3a2f
        gateway: fe80::1
        linode_id: 123
        prefix: 64
        public: true
        rdns: null
        region: us-east
        subnet_mask: ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff
        type: ipv6
      vpc:
        vpc:
        - active: true
          address: null
          address_range: null
          config_id: 12345
          database_id: null
          gateway: null
          interface_id: 12345
          ipv6_addresses:
          - slaac_address: 2001:db8:acad:1:abcd:ef12:3456:7890
          ipv6_is_public: false
          ipv6_range: 2001:db8:acad:1::/64
          linode_id: 12345
          nat_1_1: ''
          nodebalancer_id: null
          prefix: 64
          region: us-example-1
          subnet_id: 12345
          subnet_mask: ''
          vpc_id: 12345
        - active: true
          address: null
          address_range: null
          config_id: 12345
          database_id: null
          gateway: null
          interface_id: 12345
          ipv6_addresses: []
          ipv6_is_public: false
          ipv6_range: 2001:db8:acad:2::/64
          linode_id: 12345
          nat_1_1: ''
          nodebalancer_id: null
          prefix: 64
          region: us-example-1
          subnet_id: 12345
          subnet_mask: ''
          vpc_id: 12345
  type: dict
"""


class LinodeInstance(LinodeModuleBase):
    """Module for creating and destroying Linode Instances"""

    def __init__(self) -> None:
        self.module_arg_spec = SPECDOC_META.ansible_spec

        self.mutually_exclusive = [
            ("image", "disks"),
            ("image", "configs"),
            ("interfaces", "configs"),
            ("interfaces", "disks"),
        ]

        self.results = {
            "changed": False,
            "actions": [],
            "instance": None,
            "configs": None,
            "networking": None,
        }

        self._instance: Optional[Instance] = None
        self._root_pass: str = ""

        self._original_boot_status: Optional[bool] = None
        self._restore_boot_status: bool = False

        super().__init__(
            module_arg_spec=self.module_arg_spec,
            mutually_exclusive=self.mutually_exclusive,
        )

    def _get_instance_by_label(self, label: str) -> Optional[Instance]:
        """Gets a Linode instance by label"""

        try:
            return self.client.linode.instances(Instance.label == label)[0]
        except IndexError:
            return None
        except Exception as exception:
            return self.fail(
                msg="failed to get instance {0}: {1}".format(label, exception)
            )

    def _get_desired_instance_status(self) -> str:
        booted = self.module.params.get("booted")
        disks = self.module.params.get("disks")
        configs = self.module.params.get("configs")

        if (
            not booted
            or (disks is not None and len(disks) > 0)
            or (configs is not None and len(configs) > 0)
        ):
            return "offline"

        return "running"

    def _get_boot_config(self) -> Optional[Config]:
        config_label = self.module.params.get("boot_config_label")

        if config_label is not None:
            # Find the config with the matching label
            return next(
                (
                    config
                    for config in self._instance.configs
                    if config.label == config_label
                ),
                None,
            )

        if len(self._instance.configs) > 0:
            return self._instance.configs[0]

        return None

    def _get_disk_by_label(self, label: str) -> Optional[Disk]:
        # Find the disk with the matching label
        return next(
            (disk for disk in self._instance.disks if disk.label == label), None
        )

    def _get_networking(self) -> Dict[str, Any]:
        return self.client.get(
            "/linode/instances/{0}/ips".format(self._instance.id)
        )

    @staticmethod
    def _device_to_param_mapping(device: Union[Disk, Volume]) -> Dict[str, int]:
        id_key = ""

        if isinstance(device, Volume):
            id_key = "volume_id"

        if isinstance(device, Disk):
            id_key = "disk_id"

        return {id_key: device.id}

    def _compare_param_to_device(
        self, device_param: Dict[str, Any], device: Union[Disk, Volume]
    ) -> bool:
        if device is None or device_param is None:
            return device == device_param

        device_mapping = self._device_to_param_mapping(device)

        disk_label = device_param.get("disk_label")
        if disk_label is not None:
            disk = self._get_disk_by_label(disk_label)
            if disk is None:
                self.fail(msg="invalid disk specified")

            device_param = {"disk_id": disk.id}

        return filter_null_values(device_mapping) == filter_null_values(
            device_param
        )

    @staticmethod
    def _interfaces_equivalent(
        local_interface: Dict[str, Any], remote_interface: Dict[str, Any]
    ) -> bool:
        """
        Returns whether the given user-defined and remote interfaces are equivalent.
        """

        def __compare_ipv4(
            local: Dict[str, Any], remote: Dict[str, Any]
        ) -> bool:
            local, remote = copy.deepcopy(local), copy.deepcopy(remote)

            local_nat = local.pop("nat_1_1", None)
            remote_nat = remote.pop("nat_1_1", None)
            if local_nat is not None:
                if remote_nat is None:
                    return False

                if local_nat not in ("any", remote_nat):
                    return False

            return matching_keys_eq(local, remote)

        def __compare_ipv6_range(
            local: Dict[str, Any], remote: Dict[str, Any]
        ) -> bool:
            local, remote = copy.deepcopy(local), copy.deepcopy(remote)

            # Diff `range` field with respect for semantic equality
            if not pop_and_compare_optional_attribute(
                local, remote, "range", auto_alloc_ranges_equivalent
            ):
                return False

            return matching_keys_eq(local, remote)

        def __compare_ipv6(
            local: Dict[str, Any], remote: Dict[str, Any]
        ) -> bool:
            local, remote = copy.deepcopy(local), copy.deepcopy(remote)

            # Diff ranges
            local_ranges, remote_ranges = local.pop("ranges", []), remote.pop(
                "ranges", []
            )
            if len(local_ranges) != len(remote_ranges):
                return False

            for local_range, remote_range in zip(local_ranges, remote_ranges):
                if not __compare_ipv6_range(local_range, remote_range):
                    return False

            # Diff SLAAC
            local_slaac, remote_slaac = local.pop("slaac", []), remote.pop(
                "slaac", []
            )
            if len(local_slaac) != len(remote_slaac):
                return False

            for local_slaac, remote_slaac in zip(local_slaac, remote_slaac):
                if not __compare_ipv6_range(local_slaac, remote_slaac):
                    return False

            # Compare other matching fields
            return matching_keys_eq(local, remote)

        # Root-level diff
        local_interface = copy.deepcopy(local_interface)
        remote_interface = copy.deepcopy(remote_interface)

        if not pop_and_compare_optional_attribute(
            local_interface, remote_interface, "ipv4", __compare_ipv4
        ):
            return False

        if not pop_and_compare_optional_attribute(
            local_interface, remote_interface, "ipv6", __compare_ipv6
        ):
            return False

        return matching_keys_eq(local_interface, remote_interface)

    @staticmethod
    def _compare_config_interfaces(
        local_interfaces: List[Dict[str, Any]],
        remote_interfaces: List[Dict[str, Any]],
    ) -> bool:
        """
        Returns whether the two interface lists match
        """
        # Lengths are different, return immediately
        if len(local_interfaces) != len(remote_interfaces):
            return False

        for i, local_interface in enumerate(local_interfaces):
            remote_interface = remote_interfaces[i]
            if not LinodeInstance._interfaces_equivalent(
                local_interface, remote_interface
            ):
                return False

        return True

    def _create_instance(self) -> dict:
        """Creates a Linode instance"""
        params = copy.deepcopy(self.module.params)

        if "root_pass" in params.keys() and params.get("root_pass") is None:
            params.pop("root_pass")

        alerts = params.get("alerts")
        if alerts is not None:
            allowed_create_keys = {"system_alerts", "user_alerts"}
            provided_disallowed = sorted(
                k
                for k, v in alerts.items()
                if k not in allowed_create_keys and v is not None
            )
            if provided_disallowed:
                self.fail(
                    msg=(
                        "Only alerts.system_alerts and alerts.user_alerts "
                        "are supported during instance creation; "
                        "remove: {0}"
                    ).format(", ".join(provided_disallowed))
                )

        ltype = params.pop("type")
        region = params.pop("region")
        metadata = params.pop("metadata")

        if metadata is not None:
            params["metadata"] = self.client.linode.build_instance_metadata(
                user_data=metadata.get("user_data"),
                encode_user_data=not metadata.get("user_data_encoded"),
            )

        # The API accepts either the `interfaces` or `linode_interfaces` schema
        # depending on the interfaces `interfaces_for_new_linodes` acccount setting
        # and the `interface_generation` instance POST field.
        _linode_interfaces = params.pop("linode_interfaces")
        if _linode_interfaces is not None:
            for interface in _linode_interfaces:
                if (
                    "firewall_id" in interface
                    and interface["firewall_id"] is None
                ):
                    interface["firewall_id"] = ExplicitNullValue()

            params["interfaces"] = _linode_interfaces

        ipv4 = params.get("ipv4")
        if ipv4 is None:
            params.pop("ipv4", None)
        elif len(ipv4) != 1:
            self.fail(
                msg="ipv4 must contain exactly one reserved IPv4 address, got {0}".format(
                    len(ipv4)
                )
            )

        # If deploying from an image, require at least one authentication
        # option to be explicitly provided by the caller. This prevents
        # silently relying on API-generated passwords when the user did not
        # intend to receive them.
        if params.get("image") is not None:
            has_root_pass = "root_pass" in params and params.get("root_pass")
            has_auth_users = (
                params.get("authorized_users") is not None
                and len(params.get("authorized_users") or []) > 0
            )
            has_auth_keys = (
                params.get("authorized_keys") is not None
                and len(params.get("authorized_keys") or []) > 0
            )

            if not (has_root_pass or has_auth_users or has_auth_keys):
                self.fail(
                    msg=(
                        "When deploying from an image, one of 'root_pass',"
                        " 'authorized_users', or 'authorized_keys' must be provided"
                    )
                )

        result = {"instance": None, "root_pass": ""}

        response = self.client.linode.instance_create(ltype, region, **params)

        result["instance"] = response
        # API-generated passwords are no longer supported; avoid echoing the caller-provided secret.
        result["root_pass"] = ""

        return result

    def _param_device_to_device(
        self, device: Dict[str, Any]
    ) -> Union[Disk, Volume, None]:
        if device is None:
            return None

        disk_label = device.get("disk_label")
        disk_id = device.get("disk_id")
        volume_id = device.get("volume_id")

        if disk_label is not None:
            disk = self._get_disk_by_label(disk_label)
            if disk is None:
                self.fail(msg="invalid disk label: {0}".format(disk_label))

            return disk

        if disk_id is not None:
            return Disk(self.client, device.get("disk_id"), self._instance.id)

        if volume_id is not None:
            return Volume(self.client, device.get("volume_id"))

        return None

    def _reconcile_devices(
        self, config_params: Dict[str, Any]
    ) -> Dict[str, Union[Disk, Volume]]:
        device_params = config_params.pop("devices")
        devices = {}

        if device_params is not None:
            device_limit = int(
                max(
                    MIN_DEVICE_LIMIT,
                    min(
                        self._instance.specs.memory // MB_PER_GB,
                        MAX_DEVICE_LIMIT,
                    ),
                )
            )

            for device_suffix in generate_device_suffixes(MAX_DEVICE_LIMIT):
                device_name = "sd{0}".format(device_suffix)
                if device_name not in device_params:
                    continue

                device_dict = device_params.get(device_name)
                device = self._param_device_to_device(device_dict)
                if device is not None:
                    devices[device_name] = device
                    if len(devices) > device_limit:
                        self.fail(
                            msg=f"Too many devices specified for this instance type. "
                            f"Instance '{self._instance.label}' (type: {self._instance.type.id}, "
                            f"memory: {self._instance.specs.memory}MB) supports a maximum of "
                            f"{device_limit} devices."
                        )

        return devices

    def _create_config_register(self, config_params: Dict[str, Any]) -> Config:
        devices = self._reconcile_devices(config_params)
        try:
            config = self._instance.config_create(
                devices=devices, **filter_null_values(config_params)
            )
        except ValueError as err:
            self.fail(msg=";".join(err.args))

        self.register_action(
            "Created config {0}".format(config_params.get("label"))
        )

        return config

    def _delete_config_register(self, config: Config) -> None:
        self.register_action("Deleted config {0}".format(config.label))
        config.delete()

    def _create_disk_register(self, **params: Any) -> None:
        size = params.pop("size")

        stackscript_id = params.pop("stackscript_id", None)
        if stackscript_id is not None:
            params["stackscript"] = StackScript(self.client, stackscript_id)

        # StackScript data is expected to be specified as kwargs
        stackscript_data = params.pop("stackscript_data", None)
        if stackscript_data is not None and isinstance(stackscript_data, dict):
            params.update(stackscript_data)

        # Workaround for race condition on implicit events
        # See: TPT-2738
        self.client.polling.wait_for_entity_free(
            entity_type="disks",
            entity_id=self._instance.id,
        )

        create_poller = self.client.polling.event_poller_create(
            "disks", "disk_create", entity_id=self._instance.id
        )
        self._instance.disk_create(size, **params)

        # The disk must be ready before the next disk is created
        create_poller.wait_for_next_event_finished(
            timeout=self._timeout_ctx.seconds_remaining
        )

        self.register_action("Created disk {0}".format(params.get("label")))

    def _delete_disk_register(self, disk: Disk) -> None:
        self.register_action("Deleted disk {0}".format(disk.label))
        disk.delete()

    def _update_config_interfaces(self) -> None:
        config = self._get_boot_config()
        param_interfaces: List[Any] = self.module.params.get("interfaces")

        if config is None or param_interfaces is None:
            return

        param_interfaces = [
            drop_empty_strings(v, recursive=True) for v in param_interfaces
        ]

        remote_interfaces = [
            drop_empty_strings(v._serialize(), recursive=True)
            for v in config.interfaces
        ]

        if self._compare_config_interfaces(param_interfaces, remote_interfaces):
            return

        config.interfaces = [ConfigInterface(**v) for v in param_interfaces]

        config.save()

        self.register_action(
            "Updated interfaces for instance {0} config {1}".format(
                self._instance.label, config.id
            )
        )

    def _update_firewall(self) -> None:
        """
        Handles updates to the firewall_id field.
        """
        firewall_id = self.module.params.get("firewall_id")
        # Nothing to do
        if firewall_id in (None, -1):
            return

        # Resolve the expected firewall; fail if firewall doesn't exist
        try:
            firewall = self.client.load(Firewall, firewall_id)
        except ApiError as err:
            # Raise a readable error for missing Firewalls
            if err.status == 404:
                self.fail(
                    msg=f"Could not find Linode Firewall with id {firewall_id}"
                )

            raise err

        # Raise an error if the firewall_id assignment is not currently valid.
        # This is necessary to avoid making a large number of requests to discover
        # Firewalls and reconcile their devices.
        related_devices = [
            v
            for v in firewall.devices
            if v.entity.type == "linode" and v.entity.id == self._instance.id
        ]
        if len(related_devices) < 1:
            self.fail(
                msg="firewall_id can not be updated after Linode creation. "
                "To update Firewall attachments, refer to the 'firewall' "
                "and 'firewall_device' modules."
            )

    def _wait_for_instance_status(self, status: str) -> None:
        def poll_func() -> bool:
            self._instance.invalidate()
            return self._instance.status == status

        try:
            poll_condition(poll_func, 4, self._timeout_ctx.seconds_remaining)
        except polling.TimeoutException:
            self.fail(
                f"failed to wait for instance to reach status {status}: timeout period expired"
            )

    def _update_type(self) -> None:
        """
        Handles updates on the type field.
        """

        new_type = self.module.params.get("type")
        auto_disk_resize = self.module.params.get("auto_disk_resize")
        migration_type = self.module.params.get("migration_type")

        # Graceful handling for a potential edge case
        # where the type is stored as a string rather than
        # an instance of the Type class.
        current_type = self._instance.type
        if isinstance(current_type, linode_api4.Type):
            current_type = current_type.id

        previously_booted = self._instance.status == "running"

        if new_type is None or new_type == current_type:
            return

        resize_poller = self.client.polling.event_poller_create(
            "linode", "linode_resize", entity_id=self._instance.id
        )

        self.client.polling.wait_for_entity_free(
            "linode",
            self._instance.id,
            timeout=self._timeout_ctx.seconds_remaining,
        )

        self._instance.resize(
            new_type=new_type,
            allow_auto_disk_resize=auto_disk_resize,
            migration_type=migration_type,
        )

        self.register_action(
            f"Resized instance from type {self._instance.type.id} to {new_type}"
        )

        resize_poller.wait_for_next_event_finished(
            timeout=self._timeout_ctx.seconds_remaining
        )

        # The boot process for the instance is handled implicitly by the resize operation,
        # so we wait for the instance to reach running status if necessary.
        if previously_booted:
            self._wait_for_instance_status("running")

    def _update_region(self) -> None:
        """
        Handles updates on the region field.
        """

        new_region = self.module.params.get("region")
        migration_type = self.module.params.get("migration_type")

        # Graceful handling for a potential edge case
        # where the region is stored as a string rather than
        # an instance of the Region class.
        current_region = self._instance.region
        if isinstance(current_region, linode_api4.Region):
            current_region = current_region.id

        if new_region is None or new_region == current_region:
            return

        migration_poller = self.client.polling.event_poller_create(
            "linode", "linode_migrate_datacenter", entity_id=self._instance.id
        )

        self.client.polling.wait_for_entity_free(
            "linode",
            self._instance.id,
            timeout=self._timeout_ctx.seconds_remaining,
        )

        # TODO: Include type change in request if necessary
        # so only one migration needs to be run.
        self._instance.initiate_migration(
            region=new_region,
            migration_type=migration_type,
        )

        self.register_action(
            f"Migrated Instance from {self._instance.region.id} to {new_region}"
        )

        migration_poller.wait_for_next_event_finished(
            timeout=self._timeout_ctx.seconds_remaining
        )

    def _update_config(
        self, config: Config, config_params: Dict[str, Any]
    ) -> None:
        should_update = False
        params = filter_null_values(config_params)

        for key, new_value in params.items():
            if not hasattr(config, key):
                continue

            old_value = parse_linode_types(getattr(config, key))

            # Special handling for the ConfigInterface type
            if key == "interfaces":
                old_value = filter_null_values_recursive(
                    [
                        # v is implicitly flattened to a dict in parse_linode_types(...)
                        drop_empty_strings(v, recursive=True)
                        for v in old_value
                    ]
                )
                new_value = filter_null_values_recursive(
                    [drop_empty_strings(v, recursive=True) for v in new_value]
                )

                if not self._compare_config_interfaces(new_value, old_value):
                    should_update = True
                    config.interfaces = new_value
                    self.register_action(
                        f"Updated Interfaces for Config {config.id}: "
                        f"{json.dumps(old_value)} -> {json.dumps(new_value)}"
                    )

                continue

            # Special diffing due to handling in linode_api4-python
            if key == "devices":
                for device_key, device in vars(config.devices).items():
                    if not self._compare_param_to_device(
                        new_value[device_key], device
                    ):
                        self.fail(
                            msg="failed to update config: {0} is a non-mutable field".format(
                                "devices"
                            )
                        )

                continue

            if new_value != old_value:
                if key in linode_instance_config_mutable:
                    setattr(config, key, new_value)
                    self.register_action(
                        'Updated Config {0}: "{1}" -> "{2}"'.format(
                            key, old_value, new_value
                        )
                    )
                    should_update = True
                    continue

                self.fail(
                    msg="failed to update config: {0} is a non-mutable field".format(
                        key
                    )
                )

        if should_update:
            config.save()

    def _update_configs(self) -> List[Config]:
        current_configs = self._instance.configs

        if self.module.params.get("image") is not None:
            return []

        config_params = self.module.params["configs"] or []
        config_map: Dict[str, Config] = {}
        created_configs: List[Config] = []

        for config in current_configs:
            config_map[config.label] = config

        for config in config_params:
            config_label = config["label"]

            if config_label in config_map:
                self._update_config(config_map[config_label], config)

                del config_map[config_label]
                continue

            created_configs.append(self._create_config_register(config))

        for config in config_map.values():
            self._delete_config_register(config)

        return created_configs

    def _update_disk(self, disk: Disk, disk_params: Dict[str, Any]) -> None:
        new_size = disk_params.pop("size")

        if disk.size != new_size:
            resize_poller = self.client.polling.event_poller_create(
                "disks", "disk_resize", entity_id=self._instance.id
            )

            disk.resize(new_size)

            resize_poller.wait_for_next_event_finished(
                timeout=self._timeout_ctx.seconds_remaining
            )

            self.register_action(
                "Resized disk {0}: {1} -> {2}".format(
                    disk.label, disk.size, new_size
                )
            )
            disk._api_get()

        handle_updates(
            disk,
            filter_null_values(disk_params),
            set(),
            self.register_action,
        )

    def _update_disks(self) -> None:
        current_disks = self._instance.disks

        # Instances with implicit disks should be ignored
        if self.module.params.get("image") is not None:
            return

        disk_params = self.module.params["disks"] or []

        disk_map: Dict[str, Disk] = {}

        for disk in current_disks:
            disk_map[disk.label] = disk

        for disk in disk_params:
            disk_label = disk["label"]

            if disk_label in disk_map:
                self._update_disk(disk_map[disk_label], disk)

                del disk_map[disk_label]
                continue

            self._create_disk_register(**disk)

        if len(disk_map.values()) > 0:
            self.fail(
                msg="unable to update disks: disks must be removed manually"
            )

    def _update_instance(self) -> None:
        """Update instance handles all update functionality for the current instance"""

        params = filter_null_values(self.module.params)

        update_params = {
            k: v
            for k, v in params.items()
            if k
            not in (
                "configs",
                "disks",
                "boot_config_label",
                "reboot",
                "backups_enabled",
                "type",
                "region",
                "placement_group",
                # "ipv4" is a create-only field; excluding it prevents
                # handle_updates from comparing it against Instance.ipv4
                # (the list of current IPs) and raising a RuntimeError.
                "ipv4",
            )
        }

        handle_updates(
            self._instance, update_params, MUTABLE_FIELDS, self.register_action
        )

        backups_enabled = params.get("backups_enabled")
        if (
            backups_enabled is not None
            and self._instance.backups.enabled != backups_enabled
        ):
            if backups_enabled:
                self._instance.enable_backups()
                self.register_action("Linode instance backups enabled")
            else:
                self._instance.cancel_backups()
                self.register_action("Linode instance backups cancelled")

        needs_private_ip = self.module.params.get("private_ip")
        additional_ipv4 = self.module.params.get("additional_ipv4")

        if needs_private_ip or additional_ipv4:
            ipv4_length = len(additional_ipv4 or [])

            min_ips = 2 if needs_private_ip else 1
            if ipv4_length != len(getattr(self._instance, "ipv4")) - min_ips:
                self.fail(
                    "failed to update instance {0}: additional_ipv4 is a "
                    "non-updatable field".format(self._instance.label)
                )

        pg = params.get("placement_group")
        if pg is not None:
            if pg.get("id") != self._instance.placement_group.id:
                self.fail(
                    "failed to update instance {0}: placement_group.id is a "
                    "non-updatable field".format(self._instance.label)
                )
            if pg.get("compliant_only"):
                self.warn(
                    "placement_group.compliant_only is non-updatable and only can be "
                    "specified in the instance creation."
                )

        # Update config interfaces
        self._update_config_interfaces()

        # Update Linode interfaces
        linode_interfaces.update_linode_interfaces(self, self._instance)

        # Handle updating on the target Firewall ID
        self._update_firewall()

        # Handle migrating the instance if necessary
        self._update_region()

        # Handle updating the instance type
        self._update_type()

    def _handle_instance_boot(self) -> None:
        boot_status = self.module.params.get("booted")
        should_poll = self.module.params.get("wait")

        if boot_status is None and self._restore_boot_status:
            boot_status = self._original_boot_status

        # Wait for instance to not be busy
        self.client.polling.wait_for_entity_free(
            "linode",
            self._instance.id,
            self._timeout_ctx.seconds_remaining,
        )

        self._instance._api_get()

        event_poller = None

        if boot_status and resolve_terminal_status(self._instance) != "running":
            event_poller = self.client.polling.event_poller_create(
                "linode",
                "linode_boot",
                entity_id=self._instance.id,
            )

            self._instance.boot(self._get_boot_config())
            self.register_action(
                "Booted instance {0}".format(self.module.params.get("label"))
            )

        if (
            not boot_status
            and resolve_terminal_status(self._instance) != "offline"
        ):
            event_poller = self.client.polling.event_poller_create(
                "linode",
                "linode_shutdown",
                entity_id=self._instance.id,
            )

            self._instance.shutdown()
            self.register_action(
                "Shutdown instance {0}".format(self.module.params.get("label"))
            )

        if should_poll and event_poller is not None:
            # Poll for the instance to be booted if necessary
            event_poller.wait_for_next_event_finished(
                timeout=self._timeout_ctx.seconds_remaining
            )

    def _handle_instance_reboot(self) -> None:
        if not self.module.params.get("rebooted"):
            return

        should_poll = self.module.params.get("wait")

        # We don't want to reboot if the Linode is already offline
        if resolve_terminal_status(self._instance) != "running":
            return

        # Wait for instance to not be busy
        self.client.polling.wait_for_entity_free(
            "linode",
            self._instance.id,
            self._timeout_ctx.seconds_remaining,
        )

        self._instance._api_get()

        reboot_poller = self.client.polling.event_poller_create(
            "linode", "linode_reboot", entity_id=self._instance.id
        )

        self._instance.reboot()
        self.register_action(
            "Rebooted instance {}".format(self._instance.label)
        )

        if should_poll:
            reboot_poller.wait_for_next_event_finished(
                timeout=self._timeout_ctx.seconds_remaining
            )

    def _handle_present(self) -> None:
        """Updates the instance defined in kwargs"""

        label = self.module.params.get("label")
        should_wait = self.module.params.get("wait")

        self._instance = self._get_instance_by_label(label)
        already_exists = self._instance is not None

        if not already_exists:
            create_poller = self.client.polling.event_poller_create(
                "linode", "linode_create"
            )

            result = self._create_instance()

            self._instance = cast(Instance, result.get("instance"))
            self._root_pass = str(result.get("root_pass"))

            self.register_action("Created instance {0}".format(label))

            create_poller.set_entity_id(self._instance.id)

            if should_wait:
                create_poller.wait_for_next_event_finished(
                    timeout=self._timeout_ctx.seconds_remaining
                )

            if self.module.params.get("additional_ipv4") is not None:
                additional_ip_types = self.module.params.get("additional_ipv4")

                for ip_type in additional_ip_types:
                    self._instance.ip_allocate(public=ip_type["public"])

            self._original_boot_status = (
                resolve_terminal_status(self._instance) == "running"
            )
        else:
            self._original_boot_status = (
                resolve_terminal_status(self._instance) == "running"
            )
            self._update_instance()

        # Wait for Linode to not be busy if configs or disks need to be created
        # This eliminates the need for unnecessary polling
        disks = self.module.params.get("disks") or []
        configs = self.module.params.get("configs") or []
        created_configs: List[Config] = []

        if len(configs) > 0 or len(disks) > 0:
            self.client.polling.wait_for_entity_free(
                "linode",
                self._instance.id,
                self._timeout_ctx.seconds_remaining,
            )

            self._update_disks()

            self._instance.invalidate()

            created_configs = self._update_configs()

        # Don't reboot on instance creation
        if self.module.params.get("rebooted") is not None and already_exists:
            self._handle_instance_reboot()

        if (
            self.module.params.get("booted") is not None
            or self._restore_boot_status
        ):
            self._handle_instance_boot()

        self._instance.invalidate()
        self._instance._api_get()

        inst_result = self._instance._raw_json
        inst_result["root_pass"] = self._root_pass

        self.results["instance"] = inst_result

        # Use the configs returned directly from config_create if the API
        # hasn't propagated them yet (self._instance.configs may be empty
        # immediately after creation due to eventual consistency).
        fetched_configs = self._instance.configs
        self.results["configs"] = paginated_list_to_json(
            fetched_configs if len(fetched_configs) > 0 else created_configs
        )
        self.results["disks"] = paginated_list_to_json(self._instance.disks)
        self.results["networking"] = self._get_networking()

        instance_linode_interfaces = self._instance.linode_interfaces
        self.results["linode_interfaces"] = (
            paginated_list_to_json(instance_linode_interfaces)
            if instance_linode_interfaces is not None
            else instance_linode_interfaces
        )

    def _handle_absent(self) -> None:
        """Destroys the instance defined in kwargs"""
        label = self.module.params.get("label")

        self._instance = self._get_instance_by_label(label)

        if self._instance is not None:
            self.results["instance"] = self._instance._raw_json
            self.results["configs"] = paginated_list_to_json(
                self._instance.configs
            )
            self.results["disks"] = paginated_list_to_json(self._instance.disks)
            self.results["networking"] = self._get_networking()

            instance_linode_interfaces = self._instance.linode_interfaces
            self.results["linode_interfaces"] = (
                paginated_list_to_json(instance_linode_interfaces)
                if instance_linode_interfaces is not None
                else instance_linode_interfaces
            )

            self.register_action("Deleted instance {0}".format(label))
            self._instance.delete()

    def exec_module(self, **kwargs: Any) -> Optional[dict]:
        """Entrypoint for Instance module"""

        state = kwargs.get("state")

        if state == "absent":
            self._handle_absent()
            return self.results

        self._handle_present()

        return self.results


def main() -> None:
    """Constructs and calls the Linode instance module"""

    LinodeInstance()


if __name__ == "__main__":
    main()
