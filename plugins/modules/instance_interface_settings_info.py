#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Implementation for linode.cloud.instance_interface_settings_info module."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    instance_interface_settings as docs_parent,
)
from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    instance_interface_settings_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleResult,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    safe_find,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import Instance

module = InfoModule(
    description=[
        "Get the interface settings for a Linode instance.",
    ],
    primary_result=InfoModuleResult(
        field_name="settings",
        field_type=FieldType.dict,
        display_name="settings",
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-linode-interface-settings",
        samples=docs_parent.result_samples,
    ),
    attributes=[
        InfoModuleAttr(
            display_name="Linode ID",
            name="linode_id",
            type=FieldType.integer,
            get=lambda client, params: client.load(
                Instance,
                params.get("linode_id"),
            ).interfaces_settings._raw_json,
            description="The ID of the instance to retrieve the interface settings for.",
        ),
        InfoModuleAttr(
            display_name="linode_label",
            name="linode_label",
            type=FieldType.string,
            get=lambda client, params: safe_find(
                client.linode.instances,
                Instance.label == params.get("linode_label"),
                raise_not_found=True,
            ).interfaces_settings._raw_json,
            description="The label of the instance to retrieve the interface settings for.",
        ),
    ],
    examples=docs.specdoc_examples,
)

SPECDOC_META = module.spec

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
- Get the interface settings for a Linode instance.
module: instance_interface_settings_info
notes: []
options:
  linode_id:
    description:
    - The ID of the instance to retrieve the interface settings for.
    required: false
    type: int
  linode_label:
    description:
    - The label of the instance to retrieve the interface settings for.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get the interface settings for a Linode instance.
"""
EXAMPLES = r"""
- name: Get the interface settings for an instance by label
  linode.cloud.instance_interface_settings_info:
    label: my-instance
- name: Get the interface settings for an instance by ID
  linode.cloud.instance_interface_settings_info:
    id: 12345
"""
RETURN = r"""
settings:
  description: The returned settings.
  returned: always
  sample:
  - default_route:
      ipv4_eligible_interface_ids:
      - 123
      - 456
      ipv4_interface_id: 456
      ipv6_eligible_interface_ids:
      - 123
      ipv6_interface_id: 123
    network_helper: true
  type: dict
"""

if __name__ == "__main__":
    module.run()
