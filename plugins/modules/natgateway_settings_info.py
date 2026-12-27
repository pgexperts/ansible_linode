#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information about account-wide
limits, capability rules, and sizing boundaries for your NAT Gateways."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    natgateway_settings_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleResult,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    mapping_to_dict,
)
from ansible_specdoc.objects import FieldType

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="NAT Gateway Settings",
        field_name="settings",
        field_type=FieldType.dict,
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-natgateway-settings",
        samples=docs.result_natgateway_settings_samples,
        get=lambda client, params: mapping_to_dict(
            client.networking.natgateway_settings()
        ),
    ),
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
- Get info about a Linode NAT Gateway Settings.
module: natgateway_settings_info
notes: []
options: {}
requirements:
- python >= 3
short_description: Get info about a Linode NAT Gateway Settings.
"""
EXAMPLES = r"""
- name: Get info about the current NAT Gateway settings
  linode.cloud.natgateway_settings_info: {}
"""
RETURN = r"""
settings:
  description: The returned NAT Gateway Settings.
  returned: always
  sample:
  - allowed_ports_per_interface:
    - 4096
    - 8192
    - 16384
    maximum_autoscaling_addresses_per_natgateway: 100
    maximum_reserved_addresses_per_natgateway: 100
  type: dict
"""

if __name__ == "__main__":
    module.run()
